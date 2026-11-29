"""Learning Hub AI Service - Main FastAPI Application."""

import base64
import binascii
import os
import re
import secrets
from contextlib import asynccontextmanager

import json as _json
from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.responses import StreamingResponse
from fastapi.middleware.gzip import GZipMiddleware
from starlette.concurrency import run_in_threadpool

from src.core.clients import get_qdrant_client
from src.core.config import settings
from src.core.rate_limit import enforce_chat_rate_limit
from src.schemas.requests import (
    EssayGradeRequest,
    FlashcardGenerateRequest,
    MindmapGenerateRequest,
    QueryRequest,
    QuizGenerateFromLessonRequest,
    QuizGenerateRequest,
    RemedialQuizRequest,
)
from src.schemas.responses import (
    ChatResponse,
    Citation,
    EssayGradeResponse,
    FlashcardGenerateResponse,
    FlashcardItem,
    MindmapGenerateResponse,
    QuizGenerateResponse,
    QuizQuestion,
    TokenUsage,
)
from src.workflows.graph import build_graph
from src.schemas.recommendations import RecommendationRankRequest

workflow = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize lightweight clients on startup.

    NOTE: the sentence-transformer embedding model (~500MB) is loaded LAZILY
    on first use, never at startup — preloading it OOM-kills small dynos and
    makes /health probes fail before the service can serve traffic.
    Each init step is isolated so one failing dependency (e.g. missing API
    key) never prevents the whole service from booting.
    """
    global workflow
    import logging
    log = logging.getLogger("ai.lifespan")
    try:
        get_qdrant_client()
    except Exception:
        log.warning("Qdrant init deferred: %s", exc)
    try:
        workflow = build_graph()
    except Exception as exc:
        log.warning("Workflow build deferred: %s", exc)
        workflow = None

    # Warm up SentenceTransformer model in a background daemon thread
    # so first user request doesn't suffer 20-40s cold-start latency,
    # while keeping /health and /ready probes fast and unblocked.
    import threading

    def _warmup_embeddings():
        import time
        time.sleep(3)
        try:
            from src.utils.embeddings import get_embedding_model
            get_embedding_model()
            log.info("SentenceTransformer embedding model warmed up successfully")
        except Exception as exc:
            log.warning("Embedding model warmup deferred: %s", exc)

    threading.Thread(target=_warmup_embeddings, daemon=True).start()

    yield


app = FastAPI(
    title="Learning Hub AI Service",
    description="AI/LLM Services for Multimodal Learning Hub",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(GZipMiddleware, minimum_size=1000)


@app.post("/recommendations/rank")
async def rank_recommendations(
    payload: RecommendationRankRequest,
    x_internal_api_key: str = Header(..., alias="X-Internal-API-Key"),
):
    """Rank a backend-filterable catalog with M0/M1/M2 and safe fallback."""
    import logging
    import time
    from dataclasses import asdict

    if not secrets.compare_digest(x_internal_api_key, settings.INTERNAL_API_KEY):
        raise HTTPException(status_code=403, detail="Forbidden: Invalid Internal API Key")

    from src.recommendations.candidate_filter import (
        CandidateConstraints,
        LearnerConstraints,
        filter_candidates,
    )
    from src.recommendations.explanation_builder import build_course_explanation
    from src.recommendations.m1_semantic import M1SemanticRanker
    from src.recommendations.m2_hybrid import (
        M2HybridRanker,
        WeightedTargetSkill,
    )
    from src.recommendations.tfidf_baseline import (
        CourseDocument,
        LearnerProfile,
        TfidfBaseline,
    )

    started = time.perf_counter()
    logger = logging.getLogger("ai.recommendations")
    catalog = tuple(
        CourseDocument(
            course_id=item.course_id,
            title=item.title,
            description=item.description,
            skills=tuple(item.skills),
            skill_ids=tuple(item.skill_ids) if item.skill_ids is not None else None,
            level=item.level,
            popularity_score=item.popularity_score,
        )
        for item in payload.courses
    )
    base_profile = LearnerProfile(
        learner_key=payload.learner_key,
        goals=tuple(payload.goals or ()),
        current_skills=tuple(payload.current_skills or ()),
        target_text=payload.target_text,
    )
    filtered = filter_candidates(
        [CandidateConstraints(
            course_id=item.course_id,
            approval_status=item.approval_status,
            offer_type=item.offer_type,
            price_amount=item.price_amount,
            price_currency=item.price_currency,
            required_hours_per_week=item.required_hours_per_week,
            popularity_score=item.popularity_score,
        ) for item in payload.courses],
        LearnerConstraints(
            max_budget_amount=payload.max_budget_amount,
            budget_currency=payload.budget_currency,
            available_hours_per_week=payload.available_hours_per_week,
            purchased_course_ids=payload.purchased_course_ids,
            enrolled_course_ids=payload.enrolled_course_ids,
            completed_course_ids=payload.completed_course_ids,
            allowed_offer_types=payload.allowed_offer_types,
        ),
        payload.course_prerequisites,
        ranker_profile=base_profile,
    )
    profile = filtered.profile_for(base_profile)
    course_by_id = {item.course_id: item for item in payload.courses}
    warnings = list(filtered.missing_fields_warning)
    ranked: list[dict] = []
    components_by_id: dict[str, object] = {}
    used_version = payload.model_version
    fallback_reason = filtered.fallback_reason
    try:
        if filtered.eligible_candidate_ids:
            if payload.model_version == "M0":
                results = TfidfBaseline(catalog).rank(profile, top_k=payload.top_k)
                ranked = [{"course_id": x.course.course_id, "rank": x.rank,
                           "score": x.score, "score_components": None,
                           "reason": x.fallback_reason or x.ranking_method} for x in results]
                model_version = "m0-tfidf-v1"
                fallback_reason = results[0].fallback_reason if results else fallback_reason
            elif payload.model_version == "M1":
                ranker = getattr(app.state, "m1_recommendation_ranker", None)
                if ranker is None:
                    ranker = M1SemanticRanker()
                    app.state.m1_recommendation_ranker = ranker
                result = ranker.rank(dataset_version_id=payload.dataset_version,
                                     courses=catalog, profile=profile, top_k=payload.top_k)
                ranked = [{"course_id": x.course_id, "rank": x.rank, "score": x.score,
                           "score_components": None,
                           "reason": "semantic_match" if x.score is not None else result.fallback_reason}
                          for x in result.ranked_courses]
                model_version = result.model_version
                fallback_reason = result.fallback_reason
            else:
                ranker = getattr(app.state, "m1_recommendation_ranker", None)
                if ranker is None:
                    ranker = M1SemanticRanker()
                    app.state.m1_recommendation_ranker = ranker
                hybrid = M2HybridRanker(ranker)
                targets = None if payload.target_skill_ids is None else tuple(
                    WeightedTargetSkill(skill_id=item["skill_id"], label=item["label"],
                                        weight=item["weight"])
                    for item in payload.target_skill_ids
                )
                result = hybrid.rank(
                    dataset_version_id=payload.dataset_version, courses=catalog,
                    profile=profile, target_skills=targets,
                    current_skill_ids=payload.current_skill_ids,
                    target_level=payload.target_level,
                    skill_prerequisites=payload.skill_prerequisites,
                    top_k=payload.top_k,
                )
                ranked = [{"course_id": x.course.course_id, "rank": x.rank,
                           "score": x.components.score,
                           "score_components": x.components.as_dict(),
                           "reason": x.components.completeness}
                          for x in result.ranked_courses]
                components_by_id = {x.course.course_id: x.components
                                    for x in result.ranked_courses}
                model_version = result.model_version
                fallback_reason = result.semantic_fallback_reason
                if result.roadmap_warning:
                    warnings.append(result.roadmap_warning)
                roadmap = ([asdict(step) for step in result.skill_roadmap]
                           if result.skill_roadmap is not None else None)
        else:
            model_version = payload.model_version
            roadmap = None
    except Exception as exc:
        logger.exception("Recommendation ranker failed; returning safe fallback")
        warnings.append("ranker_unavailable")
        fallback_reason = "ranker_error"
        used_version = f"{payload.model_version}-fallback"
        model_version = used_version
        roadmap = None
        eligible = [course_by_id[item] for item in filtered.fallback_candidate_ids]
        eligible.sort(key=lambda item: (item.popularity_score is None,
                                        -(item.popularity_score or 0), item.course_id))
        ranked = [{"course_id": item.course_id, "rank": index, "score": None,
                   "score_components": None, "reason": "popularity_fallback"}
                  for index, item in enumerate(eligible[:payload.top_k], 1)]

    results_out = []
    for row in ranked:
        source_course = course_by_id[row["course_id"]]
        explanation = build_course_explanation(
            course=next(course for course in catalog if course.course_id == row["course_id"]),
            learner_skill_ids=payload.current_skill_ids,
            target_skill_ids=([item["skill_id"] for item in payload.target_skill_ids]
                              if payload.target_skill_ids is not None else None),
            completed_prerequisite_skill_ids=payload.current_skill_ids,
            target_level=payload.target_level,
            score_components=components_by_id.get(row["course_id"]),
            price_amount=source_course.price_amount,
            price_currency=source_course.price_currency,
            duration_minutes=source_course.duration_minutes,
            missing_fields=filtered.missing_fields_warning,
        )
        results_out.append({**row, "explanation": asdict(explanation)})
    return {
        "request_id": payload.request_id,
        "model": payload.model_version,
        "model_version": model_version,
        "dataset_version": payload.dataset_version,
        "candidate_set_hash": __import__("hashlib").sha256(
            "\n".join(filtered.eligible_candidate_ids).encode("utf-8")
        ).hexdigest(),
        "results": results_out,
        "fallback_reason": fallback_reason,
        "missing_fields_warning": list(dict.fromkeys(warnings)),
        "skill_roadmap": roadmap,
        "latency_ms": round((time.perf_counter() - started) * 1000, 3),
    }


async def verify_internal_key(x_internal_api_key: str = Header(..., alias="X-Internal-API-Key")):
    """Verify the shared internal API key for service-to-service communication."""
    if not secrets.compare_digest(x_internal_api_key, settings.INTERNAL_API_KEY):
        raise HTTPException(status_code=403, detail="Forbidden: Invalid Internal API Key")
    return x_internal_api_key


@app.get("/")
def root():
    return {"message": "Learning Hub AI Service", "status": "running"}


@app.get("/health")
def health_check():
    """Verify health of connection pools and AI models.

    NOTE: embedding model load is lazy — the /health probe must NOT force a
    ~500MB model download into RAM during a health probe.
    """
    status_info = {
        "status": "healthy",
        "qdrant": "unknown",
        "embedding_model": "lazy",
    }

    # Ping Qdrant
    try:
        client = get_qdrant_client()
        client.get_collections()
        status_info["qdrant"] = "healthy"
    except Exception:
        status_info["qdrant"] = "unhealthy"
        status_info["status"] = "degraded"

    return status_info


@app.get("/ready")
def readiness_check():
    return {"ready": True}


@app.post("/chat/ask", response_model=ChatResponse)
async def chat_ask(
    payload: QueryRequest,
    _=Depends(verify_internal_key),
    __=Depends(enforce_chat_rate_limit),
) -> ChatResponse:
    """Process a chat query through the asynchronous AI workflow.

    Supports both personal documents (document_ids), course-scoped RAG (course_id),
    and lesson-scoped RAG (lesson_id).
    When lesson_id is provided, retrieves only from that lesson.
    When course_id is provided (without lesson_id), retrieves from all course content.
    """
    result = await workflow(
        query=payload.query,
        session_id=payload.session_id,
        user_id=payload.user_id,
        document_ids=payload.document_ids,
        course_id=payload.course_id,
        lesson_id=payload.lesson_id,
        course_title=payload.course_title,
        strict_course=payload.strict_course,
        chat_history=payload.chat_history or [],
        tutor_mode=getattr(payload, "tutor_mode", "standard") or "standard",
    )

    citations = [
        Citation(
            document_id=c.get("document_id", ""),
            chunk_id=c.get("chunk_id", ""),
            page_number=c.get("page_number"),
            text=c.get("text", ""),
            material_id=c.get("material_id", ""),
            course_id=c.get("course_id", ""),
            lesson_id=c.get("lesson_id", ""),
        )
        for c in result.get("citations", [])
    ]

    return ChatResponse(
        answer=result.get("answer", ""),
        citations=citations,
        token_usage=TokenUsage(),
    )


@app.post("/chat/ask/stream")
async def chat_ask_stream(
    payload: QueryRequest,
    _=Depends(verify_internal_key),
    __=Depends(enforce_chat_rate_limit),
):
    """Stream chat response via SSE. RAG pipeline runs sync, then Generator streams tokens."""
    import asyncio
    from src.agents.generator import generate_answer_stream
    from src.agents.grader import grade_chunks
    from src.agents.intent import classify_intent
    from src.agents.retriever import retrieve

    async def event_stream():
        try:
            # Step 1: Intent
            try:
                intent_result = await asyncio.wait_for(
                    asyncio.to_thread(classify_intent, payload.query), timeout=10.0
                )
                intent = intent_result.get("intent", "qa")
            except Exception:
                intent = "qa"

            # Greetings skip RAG entirely: answer directly with no citations.
            if intent == "greeting":
                from src.agents.generator import generate_greeting_reply
                full_greeting = generate_greeting_reply(
                    payload.query,
                    tutor_mode=getattr(payload, "tutor_mode", "standard") or "standard",
                    course_title=payload.course_title,
                    course_id=payload.course_id,
                )
                yield f"data: {_json.dumps({'type': 'meta', 'intent': intent, 'citations': []})}\n\n"
                yield f"data: {_json.dumps({'type': 'token', 'text': full_greeting})}\n\n"
                yield f"data: {_json.dumps({'type': 'done', 'answer': full_greeting})}\n\n"
                return

            # Step 2: Retrieve (Timeout 60s — matches non-stream workflow;
            # cold embedding model load ~500MB can take 20-50s on first use)
            try:
                if payload.course_id:
                    chunks = []
                    if payload.lesson_id:
                        chunks = await asyncio.wait_for(
                            asyncio.to_thread(
                                retrieve, payload.query,
                                course_id=payload.course_id, lesson_id=payload.lesson_id, limit=10,
                            ), timeout=60.0,
                        )
                    if not chunks:
                        chunks = await asyncio.wait_for(
                            asyncio.to_thread(
                                retrieve, payload.query,
                                course_id=payload.course_id, limit=10,
                            ), timeout=60.0,
                        )
                else:
                    chunks = await asyncio.wait_for(
                        asyncio.to_thread(
                            retrieve, payload.query,
                            document_ids=payload.document_ids or None,
                            user_id=payload.user_id or None, limit=10,
                        ), timeout=60.0,
                    )
                    # Soft user_id filter: retry without user_id when the
                    # strict filter yields nothing (mirrors retriever_node).
                    if not chunks and payload.document_ids and payload.user_id:
                        chunks = await asyncio.wait_for(
                            asyncio.to_thread(
                                retrieve, payload.query,
                                document_ids=payload.document_ids or None,
                                user_id=None, limit=10,
                            ), timeout=60.0,
                        )
            except Exception:
                chunks = []

            # Step 3: Grade (citation metadata enrichment happens inside
            # grade_chunks() via enrich_relevant_chunks(), shared with workflow).
            # If the grader times out or returns 0 relevant chunks:
            # - For course mode: only fall back if candidate chunks score >= 0.40,
            #   preserving course-priority redirect when off-topic
            # - For personal documents: fall back to top 5 chunks
            try:
                graded = await asyncio.wait_for(
                    asyncio.to_thread(grade_chunks, payload.query, chunks), timeout=15.0
                )
                relevant_chunks = graded.get("relevant_chunks", [])
            except Exception:
                relevant_chunks = []

            if not relevant_chunks and chunks:
                from src.agents.grader import enrich_relevant_chunks
                if payload.course_id:
                    candidates = [c for c in chunks if c.get("score", 0) >= 0.4][:5]
                    if candidates:
                        raw = [
                            {
                                "id": c.get("id", ""),
                                "text": (c.get("payload", {}) or {}).get("text", ""),
                                "score": c.get("score", 0),
                            }
                            for c in candidates
                        ]
                        relevant_chunks = enrich_relevant_chunks(raw, chunks)
                elif payload.document_ids:
                    raw = [
                        {
                            "id": c.get("id", ""),
                            "text": (c.get("payload", {}) or {}).get("text", ""),
                            "score": c.get("score", 0),
                        }
                        for c in chunks[:5]
                    ]
                    relevant_chunks = enrich_relevant_chunks(raw, chunks)

            citations = [
                {
                    "document_id": c.get("document_id", ""),
                    "chunk_id": c.get("id", ""),
                    "page_number": c.get("page_number"),
                    "text": c.get("text", "")[:200],
                    "course_id": c.get("course_id"),
                    "lesson_id": c.get("lesson_id"),
                    "material_id": c.get("material_id"),
                }
                for c in relevant_chunks
            ]
            yield f"data: {_json.dumps({'type': 'meta', 'intent': intent, 'citations': citations})}\n\n"

            # Step 4: Stream Generator
            chat_history = getattr(payload, "chat_history", None) or []
            tutor_mode = getattr(payload, "tutor_mode", "standard") or "standard"
            full_answer = ""
            try:
                async for token in generate_answer_stream(
                    payload.query,
                    relevant_chunks,
                    intent=intent,
                    chat_history=chat_history,
                    tutor_mode=tutor_mode,
                    course_id=payload.course_id,
                    course_title=payload.course_title,
                    strict_course=payload.strict_course,
                ):
                    full_answer += token
                    yield f"data: {_json.dumps({'type': 'token', 'text': token})}\n\n"
            except Exception as e:
                yield f"data: {_json.dumps({'type': 'error', 'message': str(e)})}\n\n"

            yield f"data: {_json.dumps({'type': 'done', 'answer': full_answer})}\n\n"

        except Exception as e:
            yield f"data: {_json.dumps({'type': 'error', 'message': str(e)})}\n\n"

    return StreamingResponse(event_stream(), media_type="text/event-stream")


@app.post("/study/quiz/generate", response_model=QuizGenerateResponse)
async def generate_quiz(payload: QuizGenerateRequest, _=Depends(verify_internal_key)) -> QuizGenerateResponse:
    """Generate quiz questions from context."""
    from src.agents.quiz import generate_quiz as _generate_quiz

    questions = _generate_quiz(payload.context, payload.quiz_type, payload.question_count)
    return QuizGenerateResponse(
        questions=[
            QuizQuestion(
                id=q["id"],
                question=q["question"],
                options=q["options"],
                correct_answer=q["correct_answer"],
                explanation=q.get("explanation"),
            )
            for q in questions
        ]
    )


@app.post("/study/quiz/generate-from-lesson", response_model=QuizGenerateResponse)
async def generate_quiz_from_lesson(payload: QuizGenerateFromLessonRequest, _=Depends(verify_internal_key)) -> QuizGenerateResponse:
    """Retrieve lesson material context from Qdrant and generate quiz."""
    from src.agents.quiz import generate_quiz as _generate_quiz
    from src.agents.retriever import retrieve

    # 1. Retrieve chunks from Qdrant associated with the lesson
    chunks = retrieve(query="", lesson_id=payload.lesson_id, limit=20)
    
    # 2. Combine chunk texts
    retrieved_text = "\n".join([chunk["payload"].get("text", "") for chunk in chunks if chunk.get("payload")])
    
    # 3. Combine with direct lesson content if any
    context_parts = []
    if retrieved_text:
        context_parts.append(retrieved_text)
    if payload.lesson_content:
        context_parts.append(payload.lesson_content)
        
    context = "\n\n".join(context_parts)
    if not context:
        # Fallback empty context warning
        context = "No content available. Ask sample general questions."

    # 4. Generate quiz questions using the AI agent
    questions = _generate_quiz(context, "quick", payload.question_count)
    return QuizGenerateResponse(
        questions=[
            QuizQuestion(
                id=q["id"],
                question=q["question"],
                options=q["options"],
                correct_answer=q["correct_answer"],
                explanation=q.get("explanation"),
            )
            for q in questions
        ]
    )


@app.post("/study/quiz/remedial", response_model=QuizGenerateResponse)
async def generate_remedial_quiz_endpoint(
    payload: RemedialQuizRequest, _=Depends(verify_internal_key)
) -> QuizGenerateResponse:
    """Generate targeted micro-quiz questions based on student's missed questions."""
    from src.agents.remedial_quiz import generate_remedial_quiz as _generate_remedial_quiz
    from src.agents.retriever import retrieve

    context = payload.lesson_content or ""
    if not context and payload.lesson_id:
        try:
            chunks = retrieve(query="", lesson_id=payload.lesson_id, limit=10)
            context = "\n".join([c["payload"].get("text", "") for c in chunks if c.get("payload")])
        except Exception:
            context = ""

    questions = _generate_remedial_quiz(
        missed_questions=payload.missed_questions,
        lesson_content=context,
        lesson_title=payload.lesson_title or "",
        question_count=payload.question_count,
    )
    return QuizGenerateResponse(
        questions=[
            QuizQuestion(
                id=q["id"],
                question=q["question"],
                options=q["options"],
                correct_answer=q["correct_answer"],
                explanation=q.get("explanation"),
            )
            for q in questions
        ]
    )


@app.post("/study/flashcards/generate", response_model=FlashcardGenerateResponse)
async def generate_flashcards(payload: FlashcardGenerateRequest, _=Depends(verify_internal_key)) -> FlashcardGenerateResponse:
    """Generate flashcards from context."""
    from src.agents.flashcard import generate_flashcards as _generate_flashcards

    items = _generate_flashcards(payload.context, payload.set_name, payload.count)
    return FlashcardGenerateResponse(
        items=[
            FlashcardItem(id=item["id"], front=item["front"], back=item["back"])
            for item in items
        ]
    )


@app.post("/study/essay/grade", response_model=EssayGradeResponse)
async def grade_essay(payload: EssayGradeRequest, _=Depends(verify_internal_key)) -> EssayGradeResponse:
    """Grade essay by comparing with source context."""
    from src.agents.essay import grade_essay as _grade_essay
    from src.agents.retriever import retrieve

    context = payload.context or ""
    # Retrieve context from Qdrant if only document_id was provided
    if not context and getattr(payload, "document_id", None):
        results = retrieve(query=payload.essay_text, document_ids=[payload.document_id], user_id=payload.user_id, limit=5)
        context = "\n".join([r["payload"]["text"] for r in results]) if results else ""

    result = _grade_essay(context, payload.essay_text)
    return EssayGradeResponse(
        score=result.get("score", 0),
        feedback=result.get("feedback", ""),
        comparisons=result.get("comparisons", []),
    )


@app.post("/study/mindmap/generate", response_model=MindmapGenerateResponse)
async def generate_mindmap_endpoint(
    payload: MindmapGenerateRequest, _=Depends(verify_internal_key)
) -> MindmapGenerateResponse:
    """Generate Markdown hierarchy for interactive Mindmap rendering."""
    from src.agents.mindmap import generate_mindmap as _generate_mindmap

    tree = _generate_mindmap(payload.content, payload.title)
    return MindmapGenerateResponse(markdown_tree=tree)


@app.post("/internal/config/sync")
async def sync_ai_config(payload: dict, _=Depends(verify_internal_key)):
    """Replace runtime Gemini keys and model with the Admin database values."""
    from src.llm.key_rotator import GeminiKeyRotator
    from src.llm.runtime_config import set_gemini_model

    keys_list = payload.get("keys", [])
    if not isinstance(keys_list, list) or len(keys_list) > 100:
        raise HTTPException(status_code=400, detail="Invalid key list")
    model_id = payload.get("model_id")
    if not isinstance(model_id, str) or not re.fullmatch(r"gemini-[A-Za-z0-9._-]{1,93}", model_id):
        raise HTTPException(status_code=400, detail="Invalid Gemini model id")
    keys_list = [
        item for item in keys_list
        if isinstance(item, dict)
        and isinstance(item.get("api_key"), str)
        and 16 <= len(item["api_key"].strip()) <= 512
    ]
    GeminiKeyRotator.get_instance().sync_keys(keys_list)
    set_gemini_model(model_id)
    return {"synced": True, "count": len(keys_list), "model_id": model_id}


@app.get("/internal/keys/status")
async def get_keys_status(_=Depends(verify_internal_key)):
    """Get active key rotator status and masked key list."""
    from src.llm.key_rotator import GeminiKeyRotator

    return GeminiKeyRotator.get_instance().get_status()


@app.post("/internal/transcribe")
async def transcribe_audio_chunk(payload: dict, _=Depends(verify_internal_key)):
    """Transcribe an audio chunk using centrally managed Gemini credentials."""
    encoded_audio = payload.get("audio_base64")
    mime_type = payload.get("mime_type", "audio/wav")
    if not isinstance(encoded_audio, str) or len(encoded_audio) > 25 * 1024 * 1024:
        raise HTTPException(status_code=413, detail="Audio chunk is too large")
    if mime_type != "audio/wav":
        raise HTTPException(status_code=400, detail="Only audio/wav is supported")
    try:
        audio_bytes = base64.b64decode(encoded_audio, validate=True)
    except (binascii.Error, ValueError):
        raise HTTPException(status_code=400, detail="Invalid audio payload") from None
    if not audio_bytes or len(audio_bytes) > 18 * 1024 * 1024:
        raise HTTPException(status_code=413, detail="Audio chunk is empty or too large")

    from src.llm.gemini_client import transcribe_audio
    try:
        text = await run_in_threadpool(transcribe_audio, audio_bytes, mime_type)
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail="No active Gemini API key is configured") from exc
    except Exception as exc:
        raise HTTPException(status_code=502, detail="Gemini transcription failed") from exc
    return {"text": text}


if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", "8001"))
    uvicorn.run(app, host="0.0.0.0", port=port)


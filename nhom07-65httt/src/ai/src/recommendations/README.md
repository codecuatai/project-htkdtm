# Recommendation rankers

## Internal rank API

`POST /recommendations/rank` accepts `model_version` (`M0`, `M1`, or `M2`),
dataset version, catalog snapshot, learner profile, eligibility constraints,
course prerequisite map, and optional skill graph. It uses the shared hard
filter before ranking and returns ranked course IDs, score/components,
evidence-backed explanation, missing-field warnings, roadmap, resolved model
version, dataset version, candidate-set hash, fallback reason, and request
latency. Send the service's `X-Internal-API-Key`; catalog and learner data must
be prepared and authorized by Backend. Ranker exceptions are logged and return
a popularity fallback over only the eligible candidate pool.

The M1 encoder stays lazy and is constructed on first semantic request so AI
service startup and health probes do not block on model download. Prewarm M1
with `precompute_catalog()` when publishing the dataset snapshot; the endpoint
reuses its process-local ranker and versioned disk cache. This endpoint currently
does not persist `RecommendationRuns`/`RecommendationItems`; durable audit
storage remains a Backend integration requirement.

## Evidence-based explanations

`explanation_builder.build_course_explanation()` emits stable reason codes,
field-level evidence and missing-field warnings from the supplied profile,
course snapshot and score components. Each evidence value carries a source
reference; unknown fields stay warnings, and no free-form model text is used.
Prerequisite completion is reported only when the caller supplies both the
required prerequisite IDs and the learner's completed IDs and all required
IDs are present. Price and duration are included only when provided. The AI
service currently builds this explanation object; durable `RecommendationRuns`
and `RecommendationItems` storage still requires Backend schemas/migration and
request-flow integration before the full audit-trail acceptance criterion is
met.

## M0 TF-IDF baseline

`TfidfBaseline` fits a fixed word unigram/bigram TF-IDF vectorizer over each
course's title, description, skills, and skill provenance fields. The learner
query combines goals, current skills, and optional target text. Unicode text
and the shared scikit-learn tokenizer handle Vietnamese and English terms; this
is lexical matching, not Vietnamese morphological segmentation. The fitted
catalog is sorted by stable course ID and cosine ties break by course ID.
Cold-start and zero-match queries use deterministic popularity fallback, then
course ID; the score scale is cosine `[0,1]` and fallback rows carry score 0
with an explicit fallback reason.

`evaluate_tfidf.py` evaluates every profile and writes Top-K CSV plus a JSON
manifest with input SHA-256 hashes, dataset/model version, Python/scikit-learn
versions, vectorizer configuration, per-profile candidate-set hashes, and
output hash. It accepts JSON arrays for test fixtures and JSONL (`.jsonl` or
`.ndjson`) course catalogs as emitted by the dataset release pipeline:

```bash
python -m src.recommendations.evaluate_tfidf \
  --courses data/releases/<version>/courses.jsonl \
  --profiles data/evaluation/profiles.json \
  --output reports/m0-topk.csv \
  --dataset-version <version> --top-k 5
```

Use the same profile file, immutable dataset version, and filtered candidate
IDs when running M1/M2. Run `compare_model_runs()` on these outputs and the
same relevance labels for scientific comparison. The manifest makes a run
auditable; exact reproduction still requires the recorded Python and library
versions and identical input bytes.

## Shared candidate set

`candidate_filter.filter_candidates()` applies approved-course, offer,
purchase/enrollment/completion, budget, weekly workload, and prerequisite
constraints once. Its result's `profile_for()` pins
`LearnerProfile.candidate_course_ids`; pass that same profile to M0, M1, and
M2. `null` candidate IDs means use the full supplied catalog only for callers
that deliberately bypass eligibility filtering; production recommendation
requests must use the filter result. An empty list means no eligible courses.
Unknown prerequisite data fails closed, and fallback ranking never relaxes a
hard constraint. Missing optional profile fields are returned in
`missing_fields_warning`.

The current ranker input deliberately excludes price and commission. They are
not ranking features and cannot increase an M2 score. Popularity is used only
when no usable M2 component exists for any candidate; it is not part of the M2
formula.

## M1 semantic embedding

M1 encodes the shared M0 `CourseDocument.text` and learner query with
`sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2`, pinned to
revision `e8f8c211226b894fcb81acc59f3b34ba3efd5f42`. The returned model version
includes both model ID and immutable revision. Cosine similarity is mapped from
`[-1, 1]` to `[0, 1]`; it is not a probability.

Call `precompute_catalog()` when publishing a dataset version to cache course
embeddings before serving requests. Compressed JSON cache files default to
`%USERPROFILE%\.cache\smartedu\m1`; set `AI_M1_CACHE_DIR` to override. Cache
keys include the dataset version, model revision, and cache schema. A content
hash rejects a changed catalog under an already-published version.

`M1SemanticRanker.rank()` returns the pinned dataset/model versions, the hash
and exact IDs of the shared filtered candidate set, Top-K IDs and normalized
cosine scores. Measure it through `benchmark_latency()` after warming the
catalog cache. For quality comparison, convert M1 and M0 Top-K outputs into
`ModelEvaluationRun` and pass both to `compare_model_runs()` with identical
held-out profiles, relevance labels, dataset version, and per-profile filtered
candidate IDs. The comparator rejects mismatched candidate sets and reports
NDCG@K, Precision@K, P50/P95 latency, and profiles with fewer than K results.
Do not claim quality improvement until approved held-out relevance labels are
available; mechanics tests with synthetic labels are not evidence of model
quality.

The caller supplies the same pre-filtered candidate IDs through
`LearnerProfile.candidate_course_ids`. An empty query uses popularity fallback
and returns a null semantic score. Tests inject a fake encoder so the lightweight
test environment does not need the large model dependencies.

## M2 hybrid and prerequisite roadmap

`M2HybridRanker` uses the required score when components are known:

`Score = 100 × (0.50 × S + 0.35 × G + 0.15 × L)`

- `S` is M1 cosine mapped to `[0, 1]`.
- `G` is the total target-skill weight covered by a course, divided by the
  total weight of target skills not already held by the learner. A known empty
  skill list is distinct from unknown (`null`) skill metadata.
- `L` is level proximity across `BEGINNER`, `INTERMEDIATE`, and `ADVANCED`;
  exact match is `1`, one level apart is `0.5`, and two levels apart is `0`.
  `ALL_LEVELS` is `1`. Unknown levels remain `null`.

The result records each component, its effective weight, completeness, model
version, and a 0–100 score. If a positive-weight component is unknown for a
candidate, remaining known weights are normalized and the result is marked
partial; unknowns are never silently converted to zero. If all components are
unknown, score is `null` and candidates use the deterministic popularity
fallback. The default weights are `0.50/0.35/0.15`.

`tune_m2_weights_on_dev()` evaluates supplied weight candidates using only a
split explicitly named `dev`; it rejects `test` and other split names. Use the
selected configuration for final test reporting, without further tuning.
Synthetic/unit-test labels verify mechanics only and must not be reported as
model-quality evidence.

`build_skill_roadmap()` takes target skill IDs, completed skill IDs, and
`skill_id -> prerequisite_skill_ids`. It returns a stable topological order,
omits completed prerequisites, and raises explicit errors for unknown graph
nodes, unknown prerequisite data, or cycles. The taxonomy and prerequisite
mapping must come from an approved, versioned source; the ranker does not invent
or infer that graph.

`m2_ablation_weights()` provides the full model, without-`G`, and without-`L`
configurations with remaining weights normalized. Evaluate these on the same
dev/test profiles and candidate sets; use dev only for choosing weights.

M2's default weights and all three component values are recorded in each result;
price, commission, and popularity do not enter the scored formula. Popularity
only orders candidates when every candidate has no calculable component. Weight
tuning accepts only `split_name="dev"`, validates candidate sets and labels,
and selects by NDCG@K. The `split_name` flag is a guardrail, not proof of data
provenance: callers must supply a dev-only case file and keep the test split
sealed until final reporting. No approved taxonomy or relevance set is currently
in the repository, so code-level support does not imply measured model quality
or a confirmed roadmap from the taxonomy owner.

## Fair offline evaluation

Use the same held-out learner profiles, dataset version, and filtered candidate
IDs for M0, M1, and M2. `compare_model_runs()` rejects runs with different
candidate sets or dataset versions, duplicate results, or results outside the
shared candidate set. It reports macro `NDCG@K`, `Precision@K`, profiles
returning fewer than K items, and P50/P95 latency. `benchmark_latency()`
collects end-to-end timings after warmup; precompute the M1 catalog before
benchmarking and use at least 100 measured calls for a P95 report.
`acceptance_summary()` reports each model against the proposed Precision@5,
NDCG lift, and P95 thresholds, including misses and a null lift when M0 has
zero NDCG. It does not claim success when required ground-truth data is absent.

The repository includes M0 and the shared metric comparator, but no approved
held-out relevance labels or production prerequisite taxonomy. Therefore no
real M0/M1/M2 quality comparison or group consensus is claimed until those
inputs are supplied and evaluated on the same splits.

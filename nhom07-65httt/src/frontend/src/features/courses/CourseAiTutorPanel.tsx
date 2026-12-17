/* eslint-disable react-hooks/set-state-in-effect, react-hooks/preserve-manual-memoization, react-hooks/purity */
import { useState, useRef, useEffect, useCallback, type KeyboardEvent } from 'react'
import {
  Send,
  Sparkles,
  RotateCcw,
  BookOpen,
  GraduationCap,
  ListChecks,
  Lightbulb,
  Baby,
  Sparkle,
  Code,
  Compass,
  HelpCircle,
  X,
  ChevronDown,
  Copy,
  Check,
  ArrowUpRight,
} from 'lucide-react'
import { Card } from '../../components/ui/Card'
import { Button } from '../../components/ui/Button'
import { Dropdown } from '../../components/ui/Dropdown'
import { Markdown } from '../../components/ui/Markdown'
import { Badge } from '../../components/ui/Badge'
import {
  chatApi,
  type Citation as ApiCitation,
  type ChatMessage as ApiChatMessage,
  type Lesson,
} from '../../services/api'
import type { Message } from '../../types'
import { cn } from '../../utils/cn'

interface CourseAiTutorPanelProps {
  courseId: string
  courseTitle: string
  currentLesson?: Lesson | null
  onOpenQuiz?: () => void
  onClose?: () => void
  className?: string
}

type ScopeType = 'lesson' | 'course'

const TUTOR_MODES = [
  { id: 'standard', label: 'Tiêu chuẩn', shortLabel: 'Tiêu chuẩn', icon: Sparkles, desc: 'Giải thích đầy đủ, chuẩn học thuật' },
  { id: 'socratic', label: 'Socratic (Gợi mở)', shortLabel: 'Gợi mở', icon: Compass, desc: 'Đặt câu hỏi dẫn dắt, không giải ngay' },
  { id: 'eli5', label: 'Dễ hiểu (ELI5)', shortLabel: 'Dễ hiểu', icon: Baby, desc: 'Diễn đạt đơn giản cho người mới' },
  { id: 'analogy', label: 'Ẩn dụ đời thực', shortLabel: 'Ẩn dụ', icon: Sparkle, desc: 'Ví von hình tượng thực tế gần gũi' },
  { id: 'code_deepdive', label: 'Code sâu & Kỹ thuật', shortLabel: 'Kỹ thuật', icon: Code, desc: 'Đi sâu bản chất kỹ thuật & cấu trúc' },
]

const RE_EXPLAIN_MODES = TUTOR_MODES.filter((m) => m.id !== 'standard')

export function CourseAiTutorPanel({
  courseId,
  courseTitle,
  currentLesson,
  onOpenQuiz,
  onClose,
  className,
}: CourseAiTutorPanelProps) {
  const [scope, setScope] = useState<ScopeType>('lesson')
  const [tutorMode, setTutorMode] = useState<string>('standard')
  const [input, setInput] = useState('')
  const [messages, setMessages] = useState<Message[]>([])
  const [sessionId, setSessionId] = useState<string | null>(null)
  const [isSending, setIsSending] = useState(false)
  const [loadingSession, setLoadingSession] = useState(true)
  const [copiedId, setCopiedId] = useState<string | null>(null)

  const messagesEndRef = useRef<HTMLDivElement>(null)
  const textareaRef = useRef<HTMLTextAreaElement>(null)

  const sessionStorageKey = `course_ai_session_${courseId}`

  // Initialize or restore session for this course
  const initSession = useCallback(async (forceNew = false) => {
    setLoadingSession(true)
    try {
      const savedSessionId = !forceNew ? localStorage.getItem(sessionStorageKey) : null
      if (savedSessionId) {
        try {
          const res = await chatApi.listMessages(savedSessionId)
          const items: ApiChatMessage[] = res.data.items || []
          const loadedMsgs: Message[] = items.map((m: ApiChatMessage, idx: number) => ({
            id: m.id || `hist-${idx}`,
            role: m.role as 'user' | 'assistant',
            content: m.content,
            timestamp: new Date(m.created_at).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
            citations: (m.citations || []).map((c: ApiCitation, i: number) => ({
              id: `cite-${i}`,
              label: c.lesson_id
                ? `[${i + 1}] Bài học (Trang ${c.page_number || '?'})`
                : `[${i + 1}] Tài liệu khóa học (Trang ${c.page_number || '?'})`,
            })),
          }))
          setSessionId(savedSessionId)
          setMessages(loadedMsgs)
          setLoadingSession(false)
          return
        } catch {
          localStorage.removeItem(sessionStorageKey)
        }
      }

      const title = `Gia sư: ${courseTitle.slice(0, 35)}`
      const createRes = await chatApi.createSession({
        course_id: courseId,
        lesson_id: currentLesson?.id,
        title,
      })
      const newSession = createRes.data
      setSessionId(newSession.id)
      localStorage.setItem(sessionStorageKey, newSession.id)
      setMessages([])
    } catch (err) {
      console.error('Failed to initialize course AI session:', err)
    } finally {
      setLoadingSession(false)
    }
  }, [courseId, courseTitle, currentLesson?.id, sessionStorageKey])

  useEffect(() => {
    initSession()
  }, [initSession])

  // Auto-resize textarea up to 120px
  useEffect(() => {
    const el = textareaRef.current
    if (!el) return
    el.style.height = 'auto'
    el.style.height = `${Math.min(el.scrollHeight, 120)}px`
  }, [input])

  // Scroll to bottom smoothly on message change
  const lastMsg = messages[messages.length - 1]
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages.length, isSending, lastMsg?.content?.length])

  // Scope default logic
  useEffect(() => {
    if (!currentLesson && scope === 'lesson') {
      setScope('course')
    }
  }, [currentLesson, scope])

  const handleCopy = async (id: string, content: string) => {
    try {
      await navigator.clipboard.writeText(content)
      setCopiedId(id)
      setTimeout(() => setCopiedId((prev) => (prev === id ? null : prev)), 1800)
    } catch {
      // Clipboard may be unavailable in restricted contexts
    }
  }

  const handleSend = async (queryText?: string, overrideMode?: string) => {
    const textToSend = (queryText || input).trim()
    if (!textToSend || isSending) return

    let currentSid = sessionId
    if (!currentSid) {
      await initSession()
      currentSid = localStorage.getItem(sessionStorageKey)
    }
    if (!currentSid) return

    if (!queryText) {
      setInput('')
    }

    const mode = overrideMode || tutorMode
    const now = new Date()
    const ts = `${now.getHours().toString().padStart(2, '0')}:${now.getMinutes().toString().padStart(2, '0')}`

    const userMsgId = `user-${Date.now()}`
    const userMsg: Message = {
      id: userMsgId,
      role: 'user',
      content: textToSend,
      timestamp: ts,
    }

    const aiMsgId = `ai-${Date.now() + 1}`
    const aiPlaceholder: Message = {
      id: aiMsgId,
      role: 'assistant',
      content: '',
      timestamp: ts,
      citations: [],
    }

    setMessages((prev) => [...prev, userMsg, aiPlaceholder])
    setIsSending(true)

    const appendToken = (chunk: string) => {
      setMessages((prev) =>
        prev.map((m) => (m.id === aiMsgId ? { ...m, content: m.content + chunk } : m))
      )
    }

    const applyCitations = (cites: ApiCitation[]) => {
      setMessages((prev) =>
        prev.map((m) =>
          m.id === aiMsgId
            ? {
                ...m,
                citations: cites.map((c, i) => ({
                  id: `cite-${i}`,
                  label: c.lesson_id
                    ? `[${i + 1}] Bài học (Trang ${c.page_number || '?'})`
                    : `[${i + 1}] Khóa học (Trang ${c.page_number || '?'})`,
                })),
              }
            : m
        )
      )
    }

    const targetLessonId = scope === 'lesson' && currentLesson ? currentLesson.id : undefined

    try {
      const controller = new AbortController()
      let streamTimeout: ReturnType<typeof setTimeout> | null = setTimeout(() => {
        controller.abort()
      }, 15000)

      const clearStreamTimeout = () => {
        if (streamTimeout) {
          clearTimeout(streamTimeout)
          streamTimeout = null
        }
      }

      try {
        const streamRes = await chatApi.askStream(
          {
            session_id: currentSid,
            query: textToSend,
            course_id: courseId,
            lesson_id: targetLessonId,
            course_title: courseTitle,
            strict_course: true,
            tutor_mode: mode,
          },
          (token) => {
            clearStreamTimeout()
            appendToken(token)
          },
          (meta) => {
            clearStreamTimeout()
            if (meta.citations) applyCitations(meta.citations)
          },
          controller.signal
        )
        clearStreamTimeout()
        if (streamRes.citations?.length) {
          applyCitations(streamRes.citations)
        }
      } catch (streamErr) {
        clearStreamTimeout()
        const fallbackRes = await chatApi.ask({
          session_id: currentSid,
          query: textToSend,
          course_id: courseId,
          lesson_id: targetLessonId,
          course_title: courseTitle,
          strict_course: true,
          tutor_mode: mode,
        })
        const data = fallbackRes.data
        setMessages((prev) =>
          prev.map((m) =>
            m.id === aiMsgId
              ? {
                  ...m,
                  content: data.answer,
                  citations:
                    data.citations?.map((c: ApiCitation, i: number) => ({
                      id: `cite-${i}`,
                      label: c.lesson_id
                        ? `[${i + 1}] Bài học (Trang ${c.page_number || '?'})`
                        : `[${i + 1}] Khóa học (Trang ${c.page_number || '?'})`,
                    })) || [],
                }
              : m
          )
        )
        void streamErr
      }
    } catch {
      setMessages((prev) =>
        prev.map((m) =>
          m.id === aiMsgId
            ? {
                ...m,
                content:
                  'Xin lỗi, không thể kết nối đến Gia sư AI. Vui lòng kiểm tra kết nối mạng và thử lại sau giây lát.',
              }
            : m
        )
      )
    } finally {
      setIsSending(false)
    }
  }

  const handleReExplain = (mode: string, quote?: string) => {
    if (isSending) return
    const modeObj = TUTOR_MODES.find((m) => m.id === mode)
    const label = modeObj ? modeObj.label : mode
    const prompt = quote
      ? `Hãy giải thích lại phần sau theo phong cách ${label}: "${quote.slice(0, 160)}..."`
      : `Hãy giải thích lại nội dung trên theo phong cách ${label}.`
    handleSend(prompt, mode)
  }

  const handleKeyDown = (e: KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      handleSend()
    }
  }

  const quickPrompts =
    scope === 'lesson' && currentLesson
      ? [
          { text: 'Tóm tắt trọng tâm bài học này', icon: Lightbulb },
          { text: 'Giải thích các khái niệm cốt lõi', icon: BookOpen },
          { text: 'Cho ví dụ minh họa hoặc thực hành', icon: Code },
          { text: 'Đặt câu hỏi thử thách tư duy', icon: HelpCircle },
        ]
      : [
          { text: 'Tổng quan cấu trúc và mục tiêu khóa học', icon: BookOpen },
          { text: 'Lộ trình kiến thức từ cơ bản đến nâng cao', icon: GraduationCap },
          { text: 'Kỹ năng quan trọng nhất cần nắm', icon: Lightbulb },
          { text: 'Khóa học gồm những chủ đề cốt lõi nào?', icon: HelpCircle },
        ]

  const showTyping =
    isSending &&
    (!lastMsg || lastMsg.role === 'user' || (lastMsg.role === 'assistant' && !lastMsg.content.trim()))

  const activeModeObj = TUTOR_MODES.find((m) => m.id === tutorMode) || TUTOR_MODES[0]
  const ActiveModeIcon = activeModeObj.icon
  const contextLabel =
    scope === 'lesson' && currentLesson ? currentLesson.title : courseTitle

  return (
    <Card
      className={cn(
        'flex flex-col h-[720px] max-h-[82vh] overflow-hidden border-border bg-surface-elevated shadow-sm',
        className
      )}
    >
      {/* 1. Unified Clean Header */}
      <div className="shrink-0 border-b border-border/80 bg-surface-elevated px-4 pt-3.5 pb-3 space-y-2.5">
        <div className="flex items-start justify-between gap-3">
          <div className="flex items-center gap-2.5 min-w-0">
            <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-xl bg-primary/10 text-primary ring-1 ring-primary/15">
              <Sparkles className="h-4 w-4" />
            </div>
            <div className="min-w-0">
              <h2 className="text-sm font-semibold text-foreground leading-tight">
                Gia sư AI
              </h2>
              <p
                className="mt-0.5 text-xs text-muted-foreground truncate"
                title={contextLabel}
              >
                {contextLabel}
              </p>
            </div>
          </div>

          <div className="flex items-center gap-1 shrink-0">
            <Button
              size="sm"
              variant="ghost"
              onClick={() => initSession(true)}
              disabled={isSending || loadingSession}
              className="h-8 w-8 p-0 rounded-lg text-muted-foreground hover:text-foreground"
              title="Bắt đầu hội thoại mới"
            >
              <RotateCcw className="h-3.5 w-3.5" />
            </Button>
            {onClose && (
              <Button
                size="sm"
                variant="ghost"
                onClick={onClose}
                className="h-8 w-8 p-0 rounded-lg text-muted-foreground hover:text-foreground"
                title="Đóng trợ lý AI (Esc)"
              >
                <X className="h-4 w-4" />
              </Button>
            )}
          </div>
        </div>

        {/* Slim Scope Switcher + Quiz Action */}
        <div className="flex items-center justify-between gap-2">
          <div className="inline-flex rounded-lg bg-muted/60 p-0.5 text-xs">
            <button
              type="button"
              onClick={() => setScope('lesson')}
              disabled={!currentLesson}
              className={cn(
                'flex items-center gap-1.5 rounded-md px-2.5 py-1 font-medium transition-all',
                scope === 'lesson'
                  ? 'bg-background text-foreground shadow-2xs'
                  : 'text-muted-foreground hover:text-foreground disabled:opacity-45'
              )}
              title={currentLesson ? `Ưu tiên: ${currentLesson.title}` : 'Chưa chọn bài học'}
            >
              <BookOpen className="h-3.5 w-3.5 text-primary" />
              <span>Bài đang học</span>
            </button>
            <button
              type="button"
              onClick={() => setScope('course')}
              className={cn(
                'flex items-center gap-1.5 rounded-md px-2.5 py-1 font-medium transition-all',
                scope === 'course'
                  ? 'bg-background text-foreground shadow-2xs'
                  : 'text-muted-foreground hover:text-foreground'
              )}
              title="Tra cứu toàn bộ khóa học"
            >
              <GraduationCap className="h-3.5 w-3.5 text-primary" />
              <span>Toàn khóa học</span>
            </button>
          </div>

          {onOpenQuiz && currentLesson && (
            <button
              type="button"
              onClick={onOpenQuiz}
              className="inline-flex items-center gap-1.5 rounded-lg border border-border/80 bg-background px-2.5 py-1 text-xs font-medium text-foreground hover:border-primary/40 hover:text-primary transition"
              title="Mở bài trắc nghiệm nhanh cho bài học này"
            >
              <ListChecks className="h-3.5 w-3.5 text-primary" />
              <span>Trắc nghiệm</span>
            </button>
          )}
        </div>
      </div>

      {/* 2. Messages Stream */}
      <div className="flex-1 overflow-y-auto bg-muted/15 px-4 py-5 space-y-5 scrollbar-thin">
        {loadingSession ? (
          <div className="flex h-full items-center justify-center text-muted-foreground text-xs gap-2">
            <Sparkles className="h-4 w-4 animate-spin text-primary" />
            <span>Đang kết nối Gia sư AI...</span>
          </div>
        ) : messages.length === 0 ? (
          <div className="flex flex-col items-center justify-center min-h-full text-center px-2 py-6 max-w-md mx-auto">
            <div className="flex h-11 w-11 items-center justify-center rounded-2xl bg-primary/10 text-primary mb-3 ring-1 ring-primary/15">
              <Sparkles className="h-5 w-5" />
            </div>
            <h3 className="font-semibold text-sm text-foreground">
              Bạn cần giải đáp gì về bài học này?
            </h3>
            <p className="mt-1 text-xs text-muted-foreground leading-relaxed">
              Hỏi bất kỳ khái niệm nào, nhờ tóm tắt nhanh hoặc yêu cầu ví dụ thực tế gắn với nội dung khóa học.
            </p>

            <div className="mt-5 w-full grid grid-cols-1 sm:grid-cols-2 gap-2 text-left">
              {quickPrompts.map((p, idx) => {
                const Icon = p.icon
                return (
                  <button
                    key={idx}
                    type="button"
                    onClick={() => handleSend(p.text)}
                    className="group flex items-start justify-between gap-2 rounded-xl border border-border/75 bg-card p-3 text-xs text-foreground hover:border-primary/40 hover:bg-primary/[0.03] transition text-left shadow-2xs"
                  >
                    <div className="flex items-start gap-2 min-w-0">
                      <Icon className="h-3.5 w-3.5 shrink-0 text-primary mt-0.5" />
                      <span className="leading-snug font-medium text-foreground/90">{p.text}</span>
                    </div>
                    <ArrowUpRight className="h-3.5 w-3.5 shrink-0 text-muted-foreground/50 group-hover:text-primary transition mt-0.5" />
                  </button>
                )
              })}
            </div>
          </div>
        ) : (
          <>
            {messages.map((msg, msgIdx) => {
              const isUser = msg.role === 'user'
              const isLastAssistant = !isUser && msgIdx === messages.length - 1

              if (isUser) {
                return (
                  <div key={msg.id} className="flex flex-col items-end gap-1">
                    <div className="max-w-[82%] rounded-2xl rounded-br-sm bg-primary/90 px-4 py-2.5 text-sm text-primary-foreground shadow-2xs">
                      <p className="whitespace-pre-wrap leading-relaxed">{msg.content}</p>
                    </div>
                    <span className="text-[11px] text-muted-foreground/75 px-1">
                      {msg.timestamp}
                    </span>
                  </div>
                )
              }

              return (
                <div key={msg.id} className="flex items-start gap-2.5 group">
                  <div className="mt-0.5 flex h-7 w-7 shrink-0 items-center justify-center rounded-full bg-primary/10 text-primary ring-1 ring-primary/15">
                    <Sparkles className="h-3.5 w-3.5" />
                  </div>

                  <div className="flex-1 min-w-0 space-y-1.5">
                    <div className="rounded-2xl rounded-tl-sm border border-border/70 bg-card px-4 py-3 text-sm text-foreground shadow-2xs">
                      {msg.content ? (
                        <div className="max-w-none overflow-x-auto leading-relaxed">
                          <Markdown text={msg.content} />
                        </div>
                      ) : (
                        <span className="text-xs text-muted-foreground">Đang suy nghĩ...</span>
                      )}

                      {msg.citations && msg.citations.length > 0 && (
                        <div className="mt-3 pt-2.5 border-t border-border/50 flex flex-wrap items-center gap-1.5">
                          <span className="text-[11px] font-medium text-muted-foreground mr-0.5">
                            Nguồn:
                          </span>
                          {msg.citations.map((c) => (
                            <Badge
                              key={c.id}
                              variant="outline"
                              label={c.label}
                              className="text-[11px] font-normal py-0 px-2 bg-muted/40 text-muted-foreground"
                            />
                          ))}
                        </div>
                      )}
                    </div>

                    {/* Subtle Footer Actions outside bubble */}
                    {msg.content && !isSending && (
                      <div
                        className={cn(
                          'flex items-center justify-between gap-2 px-1 transition-opacity',
                          isLastAssistant ? 'opacity-100' : 'opacity-0 group-hover:opacity-100'
                        )}
                      >
                        <div className="flex items-center gap-1">
                          <Dropdown
                            align="left"
                            menuClassName="top-auto bottom-full mt-0 mb-1.5 w-52"
                            trigger={
                              <button
                                type="button"
                                className="inline-flex items-center gap-1 rounded-md px-2 py-1 text-[11px] font-medium text-muted-foreground hover:bg-muted hover:text-foreground transition"
                              >
                                <Lightbulb className="h-3 w-3 text-primary" />
                                <span>Giải thích cách khác</span>
                                <ChevronDown className="h-3 w-3 opacity-70" />
                              </button>
                            }
                            items={RE_EXPLAIN_MODES.map((m) => {
                              const Icon = m.icon
                              return {
                                id: m.id,
                                label: m.label,
                                icon: <Icon className="h-3.5 w-3.5 text-primary" />,
                              }
                            })}
                            onSelect={(modeId) => handleReExplain(modeId, msg.content)}
                          />

                          <button
                            type="button"
                            onClick={() => handleCopy(msg.id, msg.content)}
                            className="inline-flex items-center gap-1 rounded-md px-2 py-1 text-[11px] font-medium text-muted-foreground hover:bg-muted hover:text-foreground transition"
                            title="Sao chép câu trả lời"
                          >
                            {copiedId === msg.id ? (
                              <>
                                <Check className="h-3 w-3 text-emerald-500" />
                                <span className="text-emerald-600">Đã chép</span>
                              </>
                            ) : (
                              <>
                                <Copy className="h-3 w-3" />
                                <span>Sao chép</span>
                              </>
                            )}
                          </button>
                        </div>

                        <span className="text-[11px] text-muted-foreground/70">
                          {msg.timestamp}
                        </span>
                      </div>
                    )}
                  </div>
                </div>
              )
            })}

            {showTyping && (
              <div className="flex items-start gap-2.5">
                <div className="mt-0.5 flex h-7 w-7 shrink-0 items-center justify-center rounded-full bg-primary/10 text-primary ring-1 ring-primary/15">
                  <Sparkles className="h-3.5 w-3.5" />
                </div>
                <div className="inline-flex items-center gap-2 rounded-2xl rounded-tl-sm border border-border/70 bg-card px-3.5 py-2.5 text-xs text-muted-foreground shadow-2xs">
                  <div className="flex space-x-1">
                    <div className="h-1.5 w-1.5 rounded-full bg-primary animate-bounce [animation-delay:-0.3s]" />
                    <div className="h-1.5 w-1.5 rounded-full bg-primary animate-bounce [animation-delay:-0.15s]" />
                    <div className="h-1.5 w-1.5 rounded-full bg-primary animate-bounce" />
                  </div>
                  <span>Đang đối chiếu tài liệu bài học...</span>
                </div>
              </div>
            )}
            <div ref={messagesEndRef} />
          </>
        )}
      </div>

      {/* 3. Unified Floating Composer */}
      <div className="shrink-0 border-t border-border/80 bg-surface-elevated p-3">
        <div className="rounded-2xl border border-border bg-background shadow-2xs transition focus-within:border-primary/60 focus-within:ring-2 focus-within:ring-primary/15">
          <textarea
            ref={textareaRef}
            rows={1}
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={handleKeyDown}
            placeholder={
              scope === 'lesson' && currentLesson
                ? 'Hỏi Gia sư AI về bài học này...'
                : 'Hỏi Gia sư AI về toàn bộ khóa học...'
            }
            className="block w-full resize-none bg-transparent px-3.5 pt-3 pb-2 text-sm text-foreground placeholder:text-muted-foreground/75 focus:outline-none max-h-[120px]"
          />

          <div className="flex items-center justify-between gap-2 px-2.5 pb-2 pt-1">
            <Dropdown
              align="left"
              menuClassName="top-auto bottom-full mt-0 mb-2 w-56"
              trigger={
                <button
                  type="button"
                  className="inline-flex items-center gap-1.5 rounded-lg px-2 py-1 text-xs font-medium text-muted-foreground hover:bg-muted hover:text-foreground transition whitespace-nowrap"
                  title={activeModeObj.desc}
                >
                  <ActiveModeIcon className="h-3.5 w-3.5 text-primary shrink-0" />
                  <span>{activeModeObj.shortLabel}</span>
                  <ChevronDown className="h-3 w-3 opacity-65 shrink-0" />
                </button>
              }
              items={TUTOR_MODES.map((m) => {
                const Icon = m.icon
                return {
                  id: m.id,
                  label: m.label,
                  icon: <Icon className="h-4 w-4 text-primary" />,
                }
              })}
              onSelect={(id) => setTutorMode(id)}
            />

            <div className="flex items-center gap-2 shrink-0">
              <span className="hidden sm:inline text-[11px] text-muted-foreground/65 whitespace-nowrap">
                Enter gửi · Shift+Enter xuống dòng
              </span>
              <Button
                size="sm"
                onClick={() => handleSend()}
                disabled={!input.trim() || isSending}
                className="h-8 w-8 p-0 rounded-xl shrink-0"
                title="Gửi câu hỏi"
              >
                <Send className="h-3.5 w-3.5" />
              </Button>
            </div>
          </div>
        </div>
      </div>
    </Card>
  )
}

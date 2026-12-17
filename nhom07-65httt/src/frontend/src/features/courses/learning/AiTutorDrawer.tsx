import { useEffect } from 'react'
import { CourseAiTutorPanel } from '../CourseAiTutorPanel'
import type { Lesson } from '../../../services/api'

interface AiTutorDrawerProps {
  courseId: string
  courseTitle: string
  lessonTitle?: string
  currentLesson?: Lesson | null
  open: boolean
  onClose: () => void
  onOpenQuiz?: () => void
}

export function AiTutorDrawer({
  courseId,
  courseTitle,
  currentLesson,
  open,
  onClose,
  onOpenQuiz,
}: AiTutorDrawerProps) {
  useEffect(() => {
    if (!open) return
    const handleEsc = (e: KeyboardEvent) => {
      if (e.key === 'Escape') onClose()
    }
    window.addEventListener('keydown', handleEsc)
    return () => window.removeEventListener('keydown', handleEsc)
  }, [open, onClose])

  if (!open) return null

  return (
    <div
      className="fixed inset-0 z-50 flex justify-end sm:p-3"
      role="dialog"
      aria-modal="true"
      aria-label="Gia sư AI Khóa học"
    >
      {/* Backdrop */}
      <div
        className="absolute inset-0 bg-black/40 backdrop-blur-[2px] animate-fade-in"
        onClick={onClose}
      />

      {/* Unified Floating Drawer */}
      <div className="relative z-10 flex h-full w-full max-w-[520px] flex-col overflow-hidden bg-surface-elevated shadow-2xl animate-slide-in-right sm:rounded-2xl border border-border/80">
        <CourseAiTutorPanel
          courseId={courseId}
          courseTitle={courseTitle}
          currentLesson={currentLesson}
          onOpenQuiz={onOpenQuiz}
          onClose={onClose}
          className="h-full max-h-full border-0 shadow-none rounded-none"
        />
      </div>
    </div>
  )
}

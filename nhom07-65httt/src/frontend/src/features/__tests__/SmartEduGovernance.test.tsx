import { describe, it, expect, beforeEach, afterEach, vi } from 'vitest'
import { fireEvent, render, screen } from '@testing-library/react'
import {
  readCourseSmartEduMeta,
  saveCourseSmartEduMeta,
} from '../lecturer/EditCourseDetailsModal'
import { AdminCourseApprovals } from '../admin/AdminCourseApprovals'
import { AdminDatasetGovernance } from '../admin/AdminDatasetGovernance'
import api from '../../services/api'
import { useAppStore } from '../../stores/appStore'

describe('SmartEdu Lecturer Metadata (Module 8)', () => {
  beforeEach(() => {
    localStorage.clear()
  })

  it('saves and reads SmartEdu course metadata accurately', () => {
    saveCourseSmartEduMeta('course-meta-1', {
      input_skills: ['Python'],
      output_skills: ['Phân tích dữ liệu (BI)', 'SQL & Cơ sở dữ liệu'],
      prerequisites: 'Biết lập trình cơ bản',
      estimated_hours: 18,
      level: 'intermediate',
    })

    const loaded = readCourseSmartEduMeta('course-meta-1')
    expect(loaded).not.toBeNull()
    expect(loaded?.estimated_hours).toBe(18)
    expect(loaded?.level).toBe('intermediate')
    expect(loaded?.output_skills).toContain('Phân tích dữ liệu (BI)')
  })

  it('returns null when course metadata does not exist', () => {
    expect(readCourseSmartEduMeta('non-existent-id')).toBeNull()
  })
})

const MOCK_BATCHES = [
  {
    id: 'BATCH-TEST-01',
    source_name: 'Coursera & Udemy Public Catalog',
    crawled_at: '2026-11-28T07:30:00Z',
    total_records: 100,
    clean_records: 90,
    flagged_records: 10,
    status: 'reviewed' as const,
    dataset_version: null,
    reviewed_by: 'Staff Kiểm định dữ liệu',
    published_by: null,
    published_at: null,
    records: [
      {
        id: 'stg-1',
        title: 'SQL for Data Science & Analytics',
        source_platform: 'Coursera',
        source_url: 'https://www.coursera.org/learn/sql-for-data-science',
        level: 'beginner',
        quality_flags: [],
      },
      {
        id: 'stg-2',
        title: 'Machine Learning Specialization',
        source_platform: 'Coursera',
        source_url: 'https://www.coursera.org/specializations/machine-learning-introduction',
        level: 'intermediate',
        quality_flags: ['missing_duration'],
      },
    ],
  },
]

describe('AdminDatasetGovernance RBAC (Admin vs Staff)', () => {
  beforeEach(() => {
    localStorage.clear()
    vi.spyOn(api, 'get').mockResolvedValue({
      data: { items: MOCK_BATCHES },
    } as Awaited<ReturnType<typeof api.get>>)
  })

  afterEach(() => {
    vi.restoreAllMocks()
    useAppStore.setState((state) => ({
      auth: {
        ...state.auth,
        isAuthenticated: false,
        user: null,
      },
    }))
  })

  it('hides publish dataset_version button and displays STAFF warning when role is staff', async () => {
    useAppStore.setState((state) => ({
      auth: {
        ...state.auth,
        isAuthenticated: true,
        user: {
          id: 'staff-1',
          name: 'Staff User',
          email: 'staff@smartedu.vn',
          role: 'staff',
          initials: 'SU',
        },
      },
    }))

    render(<AdminDatasetGovernance />)

    await screen.findByRole('heading', { name: MOCK_BATCHES[0].source_name })

    expect(
      screen.queryByRole('button', { name: /Phát hành dataset_version/i })
    ).not.toBeInTheDocument()
    expect(screen.getByText(/Bạn đang đăng nhập với quyền/i)).toBeInTheDocument()
    expect(screen.getByText(/Quyền STAFF: Chỉ rà soát & Đề xuất/i)).toBeInTheDocument()
  })

  it('displays publish dataset_version button normally when role is admin', async () => {
    useAppStore.setState((state) => ({
      auth: {
        ...state.auth,
        isAuthenticated: true,
        user: {
          id: 'admin-1',
          name: 'Admin User',
          email: 'admin@smartedu.vn',
          role: 'admin',
          initials: 'AU',
        },
      },
    }))

    render(<AdminDatasetGovernance />)

    await screen.findByRole('heading', { name: MOCK_BATCHES[0].source_name })

    expect(
      screen.getByRole('button', { name: /Phát hành dataset_version/i })
    ).toBeInTheDocument()
    expect(screen.queryByText(/Bạn đang đăng nhập với quyền/i)).not.toBeInTheDocument()
  })
})

const MOCK_APPROVAL_COURSES = [
  {
    id: 'course-apr-1',
    title: 'Python cho Phân tích Dữ liệu',
    description: 'Khóa học phân tích dữ liệu với Python và Pandas.',
    lecturer_name: 'Trần Minh Tuấn',
    price: 499000,
    level: 'beginner',
    status: 'pending_review' as const,
    skills: ['Python', 'Phân tích dữ liệu (BI)'],
    sections_count: 4,
    lessons_count: 16,
    reviewed_by: null,
    reviewed_at: null,
    rejection_reason: null,
    submitted_at: '2026-12-01T08:00:00Z',
  },
  {
    id: 'course-apr-2',
    title: 'React & Next.js Thực Chiến',
    description: 'Xây dựng ứng dụng web hiện đại với React 19 và Next.js.',
    lecturer_name: 'Nguyễn Lan Anh',
    price: 699000,
    level: 'intermediate',
    status: 'pending_review' as const,
    skills: ['React / Next.js', 'JavaScript / TypeScript'],
    sections_count: 5,
    lessons_count: 22,
    reviewed_by: null,
    reviewed_at: null,
    rejection_reason: null,
    submitted_at: '2026-12-02T09:30:00Z',
  },
  {
    id: 'course-apr-3',
    title: 'SQL Nâng Cao cho Doanh Nghiệp',
    description: 'Tối ưu truy vấn SQL và thiết kế Data Warehouse.',
    lecturer_name: 'Lê Hoàng Nam',
    price: 550000,
    level: 'advanced',
    status: 'published' as const,
    skills: ['SQL & Cơ sở dữ liệu'],
    sections_count: 3,
    lessons_count: 12,
    reviewed_by: 'Admin SmartEdu',
    reviewed_at: '2026-11-28T10:00:00Z',
    rejection_reason: null,
    submitted_at: '2026-11-27T10:00:00Z',
  },
  {
    id: 'course-apr-4',
    title: 'Cloud & DevOps Cơ Bản',
    description: 'Nhập môn Docker và CI/CD.',
    lecturer_name: 'Phạm Quốc Bảo',
    price: 399000,
    level: 'beginner',
    status: 'rejected' as const,
    skills: ['Cloud & DevOps'],
    sections_count: 2,
    lessons_count: 8,
    reviewed_by: 'Admin SmartEdu',
    reviewed_at: '2026-11-25T14:00:00Z',
    rejection_reason: 'Chưa có bài thực hành Docker Compose cuối khóa.',
    submitted_at: '2026-11-24T14:00:00Z',
  },
]

describe('AdminCourseApprovals Search & Reject Validation', () => {
  beforeEach(() => {
    localStorage.clear()
    vi.spyOn(api, 'get').mockResolvedValue({
      data: { items: MOCK_APPROVAL_COURSES },
    } as Awaited<ReturnType<typeof api.get>>)
  })

  afterEach(() => {
    vi.restoreAllMocks()
  })

  it('filters courses accurately by keyword matching title or lecturer name', async () => {
    render(<AdminCourseApprovals />)

    await screen.findByText('Python cho Phân tích Dữ liệu')
    expect(screen.getByText('React & Next.js Thực Chiến')).toBeInTheDocument()

    const searchInput = screen.getByPlaceholderText(/Tìm theo tên khóa học hoặc giảng viên/i)

    fireEvent.change(searchInput, { target: { value: 'React' } })
    expect(screen.getByText('React & Next.js Thực Chiến')).toBeInTheDocument()
    expect(screen.queryByText('Python cho Phân tích Dữ liệu')).not.toBeInTheDocument()

    fireEvent.change(searchInput, { target: { value: 'Trần Minh Tuấn' } })
    expect(screen.getByText('Python cho Phân tích Dữ liệu')).toBeInTheDocument()
    expect(screen.queryByText('React & Next.js Thực Chiến')).not.toBeInTheDocument()
  })

  it('blocks rejection and shows warning alert when reason is empty or shorter than 10 characters', async () => {
    const postSpy = vi
      .spyOn(api, 'post')
      .mockResolvedValue({ data: {} } as Awaited<ReturnType<typeof api.post>>)

    render(<AdminCourseApprovals />)

    await screen.findByText('Python cho Phân tích Dữ liệu')

    const rejectButtons = screen.getAllByRole('button', { name: /^Từ chối$/i })
    fireEvent.click(rejectButtons[0])

    expect(screen.getByRole('dialog')).toBeInTheDocument()

    // Empty reason should be blocked
    fireEvent.click(screen.getByRole('button', { name: /Xác nhận từ chối/i }))
    expect(screen.getByRole('alert')).toHaveTextContent(/tối thiểu 10 ký tự/i)
    expect(postSpy).not.toHaveBeenCalled()

    // Reason shorter than 10 characters should also be blocked
    const reasonInput = screen.getByPlaceholderText(/Thiếu kỹ năng đầu ra/i)
    fireEvent.change(reasonInput, { target: { value: 'Quá ngắn' } })
    fireEvent.click(screen.getByRole('button', { name: /Xác nhận từ chối/i }))

    expect(screen.getByRole('alert')).toHaveTextContent(/quá ngắn|tối thiểu 10 ký tự/i)
    expect(postSpy).not.toHaveBeenCalled()
  })
})
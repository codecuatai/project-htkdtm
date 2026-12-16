import { describe, it, expect, beforeEach, afterEach, vi } from 'vitest'
import { render, screen } from '@testing-library/react'
import {
  readCourseSmartEduMeta,
  saveCourseSmartEduMeta,
} from '../lecturer/EditCourseDetailsModal'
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
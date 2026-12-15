'use client'

import { useEffect, useRef, useState } from 'react'
import { api } from '../../services/api'
import { PageHeader } from '../../components/ui/PageHeader'
import { Card } from '../../components/ui/Card'
import { Button } from '../../components/ui/Button'
import { cn } from '../../utils/cn'

const DASHBOARDS = [
  { key: 'd1', label: 'Dataset & Nguồn cung' },
  { key: 'd2', label: 'Kinh doanh & Vận hành' },
  { key: 'd3', label: 'Đào tạo & AI' },
]

interface EmbedInfo {
  superset_url: string
  dashboard_id: string
  guest_token: string
}

export function AdminBI() {
  const [active, setActive] = useState('d1')
  const [reloadKey, setReloadKey] = useState(0)
  const requestKey = `${active}:${reloadKey}`
  const [requestState, setRequestState] = useState<{ key: string; error: string | null }>({
    key: '',
    error: null,
  })
  const [supersetUrl, setSupersetUrl] = useState<string | null>(null)
  const loading = requestState.key !== requestKey
  const error = loading ? null : requestState.error
  const mountRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    let cancelled = false
    ;(async () => {
      try {
        const res = await api.get<EmbedInfo>(`/admin/bi/embed?dashboard=${active}`)
        if (!cancelled) setSupersetUrl(res.data.superset_url)
        const { embedDashboard } = await import('@superset-ui/embedded-sdk')
        if (cancelled || !mountRef.current) return
        mountRef.current.innerHTML = ''
        await embedDashboard({
          id: res.data.dashboard_id,
          supersetDomain: res.data.superset_url,
          mountPoint: mountRef.current,
          fetchGuestToken: async () => res.data.guest_token,
          dashboardUiConfig: { hideTitle: true, hideChartControls: false },
        })
        const iframe = mountRef.current.querySelector('iframe')
        if (iframe) {
          iframe.style.width = '100%'
          iframe.style.height = '100%'
          iframe.style.minHeight = '75vh'
          iframe.style.border = '0'
        }
        if (!cancelled) setRequestState({ key: requestKey, error: null })
      } catch (error: unknown) {
        if (!cancelled) {
          const status = (error as { response?: { status?: number } })?.response?.status
          const errorMessage = status === 503
            ? 'Dịch vụ BI Superset đang khởi động hoặc phản hồi chậm (503). Vui lòng bấm "Tải lại" sau vài giây.'
            : status === 404
              ? 'Không tìm thấy dashboard BI. Hãy chạy bootstrap/import dashboard cho Superset.'
              : 'Không thể kết nối dashboard BI. Vui lòng bấm "Tải lại" hoặc kiểm tra trạng thái Superset.'
          setRequestState({
            key: requestKey,
            error: errorMessage,
          })
        }
      }
    })()
    return () => {
      cancelled = true
    }
  }, [active, reloadKey, requestKey])

  return (
    <div className="space-y-4">
      <PageHeader title="BI Analytics" description="Dashboard phân tích dữ liệu (chỉ dành cho quản trị viên)" />
      <div className="flex flex-wrap gap-2">
        {DASHBOARDS.map((d) => (
          <Button
            key={d.key}
            size="sm"
            variant={active === d.key ? 'primary' : 'secondary'}
            onClick={() => setActive(d.key)}
          >
            {d.label}
          </Button>
        ))}
        <Button size="sm" variant="ghost" onClick={() => setReloadKey((k) => k + 1)}>
          Tải lại
        </Button>
        {supersetUrl && (
          <a
            href={supersetUrl}
            target="_blank"
            rel="noopener noreferrer"
            className="inline-flex items-center rounded-lg border border-border px-3 py-1.5 text-xs font-medium text-foreground hover:bg-muted transition-colors"
          >
            Mở Superset ↗
          </a>
        )}
      </div>
      <Card className="relative p-0 overflow-hidden min-h-[75vh]">
        {loading && (
          <div className="absolute inset-0 z-10 flex items-center justify-center bg-background/80 backdrop-blur-xs">
            <p className="text-sm text-muted-foreground">Đang tải dashboard BI...</p>
          </div>
        )}
        {error && <p className="p-6 text-sm text-red-500">{error}</p>}
        <div ref={mountRef} className={cn('h-[75vh] w-full', error && 'hidden')} />
      </Card>
    </div>
  )
}

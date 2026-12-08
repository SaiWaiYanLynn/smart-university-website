import { useQuery } from '@tanstack/react-query'
import { EmptyState, ErrorState, LoadingBlock, PageHeader, ResponsiveTable, StatusPill } from '../components/ui'
import { api } from '../lib/api'
import type { RequestItem } from '../lib/types'
import { REQUEST_TONE } from './Dashboard'

export default function Requests() {
  const q = useQuery({ queryKey: ['requests'], queryFn: () => api<{ items: RequestItem[] }>('/requests') })
  return (
    <div>
      <PageHeader title="My requests" subtitle="Document requests and their state." />
      <div className="mt-6">
        {q.isError ? <ErrorState error={q.error} onRetry={() => void q.refetch()} /> : !q.data ? <LoadingBlock rows={3} label="Loading your requests" /> : q.data.items.length === 0 ? <EmptyState title="No requests yet" /> : (
          <ResponsiveTable rows={q.data.items} rowKey={(r) => r.id} columns={[
            { header: 'Reference', cell: (r) => r.id }, { header: 'Type', cell: (r) => r.type }, { header: 'Submitted', cell: (r) => r.submitted },
            { header: 'Status', cell: (r) => <StatusPill tone={REQUEST_TONE[r.status] ?? 'neutral'}>{r.status_label}</StatusPill> }]} />
        )}
      </div>
    </div>
  )
}

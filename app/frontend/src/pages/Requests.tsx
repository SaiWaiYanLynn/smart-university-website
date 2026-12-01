import { useQuery } from '@tanstack/react-query'
import { EmptyState, ErrorState, LoadingBlock, PageHeader, StatusPill, TableWrap, Td, Th } from '../components/ui'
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
          <TableWrap>
            <thead><tr><Th>Reference</Th><Th>Type</Th><Th>Submitted</Th><Th>Status</Th></tr></thead>
            <tbody>{q.data.items.map((r) => <tr key={r.id}><Td>{r.id}</Td><Td>{r.type}</Td><Td>{r.submitted}</Td><Td><StatusPill tone={REQUEST_TONE[r.status] ?? 'neutral'}>{r.status_label}</StatusPill></Td></tr>)}</tbody>
          </TableWrap>
        )}
      </div>
    </div>
  )
}

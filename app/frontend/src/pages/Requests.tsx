import { useQuery } from '@tanstack/react-query'
import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { EmptyState, ErrorState, FilterChips, LoadingBlock, PageHeader, ResponsiveTable, StatusPill } from '../components/ui'
import { api } from '../lib/api'
import type { RequestItem } from '../lib/types'
import { REQUEST_TONE } from './Dashboard'

type Tab = 'all' | 'open' | 'closed'
const inTab = (tab: Tab, r: RequestItem) => tab === 'all' || (r.status === 'collected') === (tab === 'closed')

export default function Requests() {
  const [tab, setTab] = useState<Tab>('all')
  const navigate = useNavigate()
  const q = useQuery({ queryKey: ['requests'], queryFn: () => api<{ items: RequestItem[] }>('/requests') })
  const all = q.data?.items
  const items = all?.filter((r) => inTab(tab, r)) ?? []
  const count = (t: Tab) => all?.filter((r) => inTab(t, r)).length
  return (
    <div>
      <PageHeader title="My requests" subtitle="Every request you made, with its current state." />
      <div className="mt-6">
        <FilterChips<Tab> label="Filter requests" value={tab} onChange={setTab} items={[{ key: 'all', label: 'All', count: count('all') }, { key: 'open', label: 'Open', count: count('open') }, { key: 'closed', label: 'Closed', count: count('closed') }]} />
      </div>
      <div className="mt-4">
        {q.isError ? <ErrorState error={q.error} onRetry={() => void q.refetch()} /> : !all ? <LoadingBlock rows={3} label="Loading your requests" /> : items.length === 0 ? <EmptyState title="No requests here">Nothing matches this filter.</EmptyState> : (
          <ResponsiveTable rows={items} rowKey={(r) => r.id} onRowClick={(r) => navigate(`/requests/${r.id}`)} columns={[
            { header: 'Reference', cell: (r) => <Link to={`/requests/${r.id}`} className="text-primary underline-offset-4 hover:underline" onClick={(e) => e.stopPropagation()}>{r.id}</Link> },
            { header: 'Type', cell: (r) => r.type }, { header: 'Submitted', cell: (r) => r.submitted },
            { header: 'Status', cell: (r) => <StatusPill tone={REQUEST_TONE[r.status] ?? 'neutral'}>{r.status_label}</StatusPill> }]} />
        )}
      </div>
    </div>
  )
}

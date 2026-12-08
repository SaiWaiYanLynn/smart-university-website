import { useQuery } from '@tanstack/react-query'
import { Link, useParams } from 'react-router-dom'
import { RequestView } from '../components/RequestView'
import { ErrorState, LoadingBlock, StatusPill } from '../components/ui'
import { api } from '../lib/api'
import type { RequestDetail as Detail } from '../lib/types'
import { REQUEST_TONE } from './Dashboard'

export default function RequestDetail() {
  const { id } = useParams()
  const q = useQuery({ queryKey: ['request', id], queryFn: () => api<Detail>(`/requests/${id}`) })
  if (q.isError) return <ErrorState error={q.error} onRetry={() => void q.refetch()} />
  if (!q.data) return <LoadingBlock rows={4} label="Loading the request" />
  const r = q.data
  return (
    <div>
      <p className="text-body-14 text-muted-foreground"><Link to="/requests" className="hover:underline">My requests</Link> / {r.id}</p>
      <div className="mt-2 flex flex-wrap items-center gap-3"><h1 className="text-heading-32 text-foreground">{r.type}</h1><StatusPill tone={REQUEST_TONE[r.status] ?? 'neutral'}>{r.status_label}</StatusPill></div>
      <RequestView r={r} who="You" />
    </div>
  )
}

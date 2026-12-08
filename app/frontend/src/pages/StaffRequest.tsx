import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import { RequestView } from '../components/RequestView'
import { Banner, Button, Card, Dialog, ErrorState, LoadingBlock, StatusPill } from '../components/ui'
import { api, ApiError } from '../lib/api'
import type { StaffRequest as Detail } from '../lib/types'
import { REQUEST_TONE } from './Dashboard'

export default function StaffRequest() {
  const { id } = useParams()
  const qc = useQueryClient()
  const [open, setOpen] = useState(false)
  const q = useQuery({ queryKey: ['staff-request', id], queryFn: () => api<Detail>(`/staff/requests/${id}`) })
  const advance = useMutation({
    mutationFn: (expected: string) => api<Detail>(`/staff/requests/${id}/advance`, { method: 'POST', body: { expected } }),
    onSettled: async () => { setOpen(false); await Promise.all([qc.invalidateQueries({ queryKey: ['staff-request', id] }), qc.invalidateQueries({ queryKey: ['staff-queue'] })]) },
  })
  if (q.isError) return <ErrorState error={q.error} onRetry={() => void q.refetch()} />
  if (!q.data) return <LoadingBlock rows={4} label="Loading the request" />
  const r = q.data
  return (
    <div>
      <p className="text-body-14 text-muted-foreground"><Link to="/staff/queue" className="hover:underline">Queue</Link> / {r.id}</p>
      <div className="mt-2 flex flex-wrap items-center gap-3"><h1 className="text-heading-24 text-foreground">{r.type}</h1><StatusPill tone={REQUEST_TONE[r.status] ?? 'neutral'}>{r.status_label}</StatusPill></div>
      <RequestView r={r} who={r.student} extra={[['Student', `${r.student}, ${r.student_no}`]]} aside={
        <Card className="p-4">
          {advance.isError && <Banner tone="error" title="Nothing was changed" className="mb-3"><p>{advance.error instanceof ApiError ? advance.error.message : 'Try again.'}</p></Banner>}
          {r.next_action ? <Button className="w-full" onClick={() => { advance.reset(); setOpen(true) }}>{r.next_action}</Button> : <p className="text-body-14 text-muted-foreground">This request is finished.</p>}
        </Card>} />
      <Dialog open={open} title={`${r.next_action}?`} onClose={() => setOpen(false)}
        actions={<>
          <Button variant="outline" data-autofocus onClick={() => setOpen(false)}>Not now</Button>
          <Button disabled={advance.isPending} onClick={() => advance.mutate(r.status)}>Confirm</Button>
        </>}>
        <p>{r.id} of {r.student}. The student gets a notification, and the audit log records your name.</p>
      </Dialog>
    </div>
  )
}

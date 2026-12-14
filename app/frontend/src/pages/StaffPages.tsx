import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { Info } from 'lucide-react'
import { useState } from 'react'
import { Link, useNavigate, useParams } from 'react-router-dom'
import { AssistantLink } from '../components/AssistantPopup'
import { Composer, MessageList, TracePanel } from '../components/Chat'
import { Banner, Button, buttonClass, Card, Dialog, EmptyState, ErrorState, FilterChips, LoadingBlock, PageHeader, ResponsiveTable, StatCard, StatusPill } from '../components/ui'
import { api, ApiError } from '../lib/api'
import { withThinkingTime } from '../lib/assistant'
import { useAuth } from '../lib/auth'
import { can } from '../lib/rights'
import { thb } from '../lib/format'
import type { AuditItem, QueueItem, StaffConversation, StaffConversationRow, Thread } from '../lib/types'

/* ---------- Queue ---------- */
type QueueTab = 'all' | 'chat' | 'request'

export function Queue() {
  const navigate = useNavigate()
  const { user } = useAuth()
  const [tab, setTab] = useState<QueueTab>('all')
  const hasChats = can(user, 'chats')
  const hasRequests = can(user, 'requests')
  const q = useQuery({ queryKey: ['staff-queue'], queryFn: () => api<{ items: QueueItem[] }>('/staff/queue'), refetchInterval: 5000 })
  const all = q.data?.items ?? []
  const items = all.filter((i) => tab === 'all' || i.kind === tab)
  const chatsWaiting = all.filter((i) => i.kind === 'chat' && i.state === 'Waiting for staff').length
  const toReview = all.filter((i) => i.kind === 'request' && (i.state === 'Submitted' || i.state === 'Under review')).length
  const ready = all.filter((i) => i.state === 'Ready').length
  return (
    <div>
      <PageHeader title="Queue" subtitle={hasChats && hasRequests ? 'Chats and requests that wait for a person.' : hasRequests ? 'Document requests that wait for the Registrar.' : 'Chats that wait for a person.'} action={<AssistantLink to="/staff/assistant" className={buttonClass('accent')}>Ask the assistant</AssistantLink>} />
      {q.data && (
        <div className="mt-6 grid grid-cols-2 gap-3 md:grid-cols-4 md:gap-4">
          {hasChats && <StatCard tone={chatsWaiting > 0 ? 'primary' : 'plain'} label="Chats waiting" value={String(chatsWaiting)} note={chatsWaiting > 0 ? 'A student needs a person' : 'No chat waits'} />}
          {hasRequests && <StatCard label="Requests to review" value={String(toReview)} note="Submitted or under review" />}
          {hasRequests && <StatCard label="Ready to collect" value={String(ready)} note="Waiting for the student" />}
          <StatCard label="In the queue" value={String(all.length)} note={hasChats && hasRequests ? 'Chats and requests' : hasRequests ? 'Requests' : 'Chats'} />
        </div>
      )}
      {hasChats && hasRequests && (
        <div className="mt-6">
          <FilterChips<QueueTab> label="Filter the queue" value={tab} onChange={setTab} items={[
            { key: 'all', label: 'All', count: q.data ? all.length : undefined },
            { key: 'chat', label: 'Chats', count: q.data ? all.filter((i) => i.kind === 'chat').length : undefined },
            { key: 'request', label: 'Requests', count: q.data ? all.filter((i) => i.kind === 'request').length : undefined }]} />
        </div>
      )}
      <div className="mt-4">
        {q.isError ? <ErrorState error={q.error} onRetry={() => void q.refetch()} /> : !q.data ? <LoadingBlock rows={3} label="Loading the queue" /> : items.length === 0 ? (
          <EmptyState title="Nothing waits for you">New chats and requests show here.</EmptyState>
        ) : (
          <ResponsiveTable rows={items} rowKey={(i) => `${i.kind}-${i.id}`} onRowClick={(i) => navigate(i.kind === 'chat' ? `/staff/conversations/${i.id}` : `/staff/requests/${i.id}`, { state: { fromQueue: true } })} columns={[
            { header: 'Item', cell: (i) => <Link to={i.kind === 'chat' ? `/staff/conversations/${i.id}` : `/staff/requests/${i.id}`} state={{ fromQueue: true }} onClick={(e) => e.stopPropagation()} className="text-primary underline-offset-4 hover:underline">{i.title}</Link> },
            { header: 'State', cell: (i) => <StatusPill tone={i.state === 'Waiting for staff' ? 'warning' : i.state === 'Staff handling' ? 'info' : i.state === 'Ready' ? 'success' : 'neutral'}>{i.state}</StatusPill> },
            { header: 'Waiting', cell: (i) => <span className="text-muted-foreground">{i.ago}</span> }]} />
        )}
      </div>
    </div>
  )
}

/* ---------- Conversations ---------- */
export function Conversations() {
  const navigate = useNavigate()
  const q = useQuery({ queryKey: ['staff-conversations'], queryFn: () => api<{ items: StaffConversationRow[] }>('/staff/conversations'), refetchInterval: 4000 })
  return (
    <div>
      <PageHeader title="Conversations" subtitle="Chats that the assistant passed to Student Services." />
      <div className="mt-6">
        {q.isError ? <ErrorState error={q.error} onRetry={() => void q.refetch()} /> : !q.data ? <LoadingBlock rows={3} label="Loading the conversations" /> : q.data.items.length === 0 ? (
          <EmptyState title="No waiting chat">When a student sends a payment slip, the chat shows here.</EmptyState>
        ) : (
          <ul className="space-y-3">
            {q.data.items.map((c) => (
              <li key={c.id}>
                <button type="button" onClick={() => navigate(`/staff/conversations/${c.id}`)} className="card-enter card-interactive flex w-full items-center gap-4 rounded-lg border border-border bg-surface p-4 text-left shadow-sm hover:bg-surface-muted">
                  <span aria-hidden className="grid size-10 place-items-center rounded-full bg-primary-subtle text-label-14 text-primary-subtle-foreground">{c.initials}</span>
                  <span className="min-w-0 flex-1">
                    <span className="flex flex-wrap items-center gap-2"><span className="text-label-14 text-foreground">{c.student}</span><span className="text-body-12 text-muted-foreground">{c.student_no}</span>
                      <StatusPill tone={c.owner === 'waiting' ? 'warning' : 'info'}>{c.owner === 'waiting' ? 'Waiting for staff' : 'In progress'}</StatusPill></span>
                    <span className="mt-0.5 block truncate text-body-14 text-muted-foreground">{c.reason}: {c.preview}</span>
                  </span>
                  <span className="whitespace-nowrap text-body-12 text-muted-foreground">{c.ago}</span>
                </button>
              </li>
            ))}
          </ul>
        )}
      </div>
    </div>
  )
}

/* The open charge of the student, beside the slip. A person checks the slip, then records the payment. */
function FeeCard({ id, c, mine, onDone }: { id: string; c: StaffConversation; mine: boolean; onDone: () => Promise<void> }) {
  const [open, setOpen] = useState(false)
  const record = useMutation({
    mutationFn: (charge_id: number) => api(`/staff/conversations/${id}/payment`, { method: 'POST', body: { charge_id } }),
    onSettled: async () => { setOpen(false); await onDone() },
  })
  const { open: charge, last_paid } = c.fees
  return (
    <Card className="p-4">
      <h2 className="text-label-14 text-foreground">Fees</h2>
      {charge ? (
        <>
          <p className="mt-2 text-heading-24 text-foreground">{thb(charge.amount)}</p>
          <p className="text-body-12 text-muted-foreground">{charge.description}. Due {charge.due}.</p>
          <Button className="mt-3 w-full" disabled={!mine} onClick={() => { record.reset(); setOpen(true) }}>Record payment</Button>
          {!mine && <p className="mt-2 text-body-12 text-muted-foreground">Take over the chat first.</p>}
        </>
      ) : (
        <p className="mt-2 text-body-14 text-muted-foreground">No open charge.{last_paid ? ` Last payment: ${thb(last_paid.amount)} on ${last_paid.on}.` : ''}</p>
      )}
      {record.isError && <Banner tone="error" title="Nothing was changed" className="mt-3"><p>{record.error instanceof ApiError ? record.error.message : 'Try again.'}</p></Banner>}
      {charge && (
        <Dialog open={open} title="Record this payment?" onClose={() => setOpen(false)}
          actions={<>
            <Button variant="outline" data-autofocus onClick={() => setOpen(false)}>Not now</Button>
            <Button disabled={record.isPending} onClick={() => record.mutate(charge.charge_id)}>Confirm</Button>
          </>}>
          <p>{thb(charge.amount)} for {c.student.name}, {c.student.student_no}. Do this only after you checked the slip. The student gets a notification, and the audit log records your name.</p>
        </Dialog>
      )}
    </Card>
  )
}

export function ConversationDetail() {
  const { id } = useParams()
  const qc = useQueryClient()
  const [error, setError] = useState<string | null>(null)
  const q = useQuery({ queryKey: ['staff-conversation', id], queryFn: () => api<StaffConversation>(`/staff/conversations/${id}`), refetchInterval: 3000 })
  const refresh = async () => { await Promise.all([qc.invalidateQueries({ queryKey: ['staff-conversation', id] }), qc.invalidateQueries({ queryKey: ['staff-conversations'] }), qc.invalidateQueries({ queryKey: ['staff-queue'] })]) }
  const fail = (e: unknown) => setError(e instanceof ApiError ? e.message : 'Something went wrong. Try again.')
  const take = useMutation({ mutationFn: () => api(`/staff/conversations/${id}/take`, { method: 'POST' }), onSuccess: async () => { setError(null); await refresh() }, onError: fail })
  const release = useMutation({ mutationFn: () => api(`/staff/conversations/${id}/release`, { method: 'POST' }), onSuccess: async () => { await Promise.all([qc.invalidateQueries({ queryKey: ['staff-conversations'] }), qc.invalidateQueries({ queryKey: ['staff-queue'] })]) }, onError: fail })
  const navigate = useNavigate()
  const reply = useMutation({ mutationFn: (text: string) => api(`/staff/conversations/${id}/reply`, { method: 'POST', body: { text } }), onSuccess: async () => { setError(null); await refresh() }, onError: fail })
  if (q.isError) return <ErrorState error={q.error} onRetry={() => void q.refetch()} />
  if (!q.data) return <LoadingBlock rows={4} label="Loading the conversation" />
  const c = q.data
  const mine = c.owner === 'staff' && c.mine
  const stamp = c.handed_at ? new Date(c.handed_at).toLocaleString('en-GB', { day: 'numeric', month: 'long', year: 'numeric', hour: '2-digit', minute: '2-digit', hour12: false }) : '-'
  return (
    <div>
      <div className="flex flex-wrap items-center gap-3"><h1 className="text-heading-24 text-foreground">Conversation with {c.student.name}</h1><StatusPill tone={c.owner === 'waiting' ? 'warning' : 'info'}>{c.owner === 'waiting' ? 'Waiting for staff' : 'In progress'}</StatusPill></div>
      <div className="mt-6 grid gap-6 xl:grid-cols-[1fr_300px]">
        <section aria-label="Conversation" className="card-enter flex min-h-[560px] flex-col rounded-lg border border-border bg-surface shadow-sm xl:h-[calc(100vh-170px)]">
          <div className="p-4 pb-0">
            {mine ? (
              <Banner tone="info" title="You are handling this conversation"><div className="flex flex-wrap items-center justify-between gap-3"><p>The assistant is paused while you reply.</p><Button variant="outline" size="sm" disabled={release.isPending} onClick={() => release.mutate(undefined, { onSuccess: () => { qc.removeQueries({ queryKey: ['staff-conversation', id] }); navigate('/staff/conversations') } })}>Release back to assistant</Button></div></Banner>
            ) : c.owner === 'waiting' ? (
              <Banner tone="warning" title="This chat waits for staff"><div className="flex flex-wrap items-center justify-between gap-3"><p>Look at the slip. Take over the chat to reply.</p><Button size="sm" disabled={take.isPending} onClick={() => take.mutate()}>Take over</Button></div></Banner>
            ) : (
              <Banner tone="info" title={`${c.owner_name} is handling this conversation`}><p>You can read it. Only that staff member can reply.</p></Banner>
            )}
            {error && <Banner tone="error" title="That did not work" className="mt-3"><p>{error}</p></Banner>}
          </div>
          <MessageList messages={c.messages} typing={false} />
          <Composer onSend={(text) => reply.mutateAsync(text)} disabled={!mine || reply.isPending} placeholder={mine ? `Reply to ${c.student.name}` : 'Take over the chat to reply'} />
        </section>
        <aside className="space-y-4" aria-label="Details">
          <Card className="p-4 text-center"><span aria-hidden className="mx-auto grid size-10 place-items-center rounded-full bg-primary-subtle text-label-14 text-primary-subtle-foreground">{c.student.initials}</span>
            <p className="mt-2 text-label-14 text-foreground">{c.student.name}</p><p className="text-body-12 text-muted-foreground">Student ID {c.student.student_no}</p>
            <div className="mt-2 flex justify-center gap-2"><StatusPill tone="neutral">{c.student.program}</StatusPill><StatusPill tone="neutral">Year {c.student.year}</StatusPill></div></Card>
          <FeeCard id={id!} c={c} mine={mine} onDone={refresh} />
          <Card className="p-4"><h2 className="text-label-14 text-foreground">Handoff</h2>
            <dl className="mt-3 space-y-2 text-body-12">
              {([['Passed at', stamp], ['Channel', c.channel], ['Reason', c.reason ?? '-'], ['Assigned to', c.owner_name ?? 'Nobody yet']] as const).map(([k, v]) => (<div key={k}><dt className="text-muted-foreground">{k}</dt><dd className="text-label-12 text-foreground">{v}</dd></div>))}
            </dl></Card>
          <p className="flex gap-2 text-body-12 text-muted-foreground"><Info className="mt-0.5 size-4 shrink-0" aria-hidden />The assistant never reads a payment slip. You check it, and then you record the payment here or ask the assistant.</p>
        </aside>
      </div>
    </div>
  )
}

/* ---------- Ask the assistant (console) ---------- */
const SUGGESTIONS: Record<string, string[]> = {
  payments: ['How many students have not paid the tuition fee yet?', "Student 67111411 paid this semester's fee. Update the database."],
  requests: ['Which document requests are waiting for a review?'],
  library: ['Which library books are overdue or due soon?'],
  teaching: ['Which students are below 80 percent attendance?', 'Send an absence warning to them.', 'What classes do I teach this week?'],
}

export function StaffAssistant({ compact = false }: { compact?: boolean }) {
  const { user } = useAuth()
  const qc = useQueryClient()
  const [error, setError] = useState<string | null>(null)
  const [draft, setDraft] = useState<string | null>(null)
  const q = useQuery({ queryKey: ['assistant'], queryFn: () => api<Thread>('/assistant') })
  const send = useMutation({
    mutationFn: (text: string) => withThinkingTime(() => api('/assistant/messages', { method: 'POST', body: { text } })),
    onMutate: (text) => { setError(null); setDraft(text) },
    onSuccess: async () => {
      const views = ['assistant', 'staff-queue', 'staff-audit', 'staff-conversation', 'staff-fees', 'staff-loans', 'instructor-overview', 'instructor-class', 'instructor-advisees']
      await Promise.all(views.map((view) => qc.invalidateQueries({ queryKey: [view] })))
    },
    onError: (e) => setError(e instanceof ApiError ? e.message : 'The message was not sent. Try again.'),
    onSettled: () => setDraft(null),
  })
  const t = q.data
  const messages = [...(t?.messages ?? []), ...(draft ? [{ id: -1, sender: 'user' as const, sender_name: null, body: draft, at: '', time: '', day: t?.messages.at(-1)?.day ?? '', file: null, trace: null, mode: null, pending: false, kind: null, channel: 'web' }] : [])]
  const suggestions = user?.role === 'instructor' ? SUGGESTIONS.teaching : ['payments', 'requests', 'library'].filter((r) => can(user, r)).flatMap((r) => SUGGESTIONS[r])
  const trace = [...(t?.messages ?? [])].reverse().find((m) => m.sender === 'assistant' && m.trace)?.trace
  const chat = (
    <section aria-label="Chat with the assistant" className={`flex min-w-0 flex-col ${compact ? 'min-h-0 flex-1' : 'card-enter min-h-[560px] rounded-lg border border-border bg-surface shadow-sm xl:h-[calc(100vh-150px)]'}`}>
      {q.isError ? <div className="p-6"><ErrorState error={q.error} onRetry={() => void q.refetch()} /></div> : !t ? <div className="flex-1 p-6"><p role="status" className="text-body-14 text-muted-foreground">Loading the chat</p></div> : (
        <MessageList messages={messages} typing={send.isPending} empty={
          <div className="max-w-md text-center"><p className="text-heading-20 text-foreground">What do you need?</p>
            <p className="mt-1 text-body-14 text-muted-foreground">{user?.role === 'instructor' ? 'Ask about your classes, attendance and advisees.' : `Ask about the work of ${user?.unit ?? 'your unit'}.`} Type yes to confirm a change.</p>
            <div className="mt-4 flex flex-col gap-2">{suggestions.map((s) => <button key={s} type="button" onClick={() => send.mutate(s)} className="rounded-md border border-border-strong px-3 py-2 text-left text-body-14 text-foreground hover:bg-surface-muted">{s}</button>)}</div></div>} />
      )}
      {error && <div className="px-4 pb-2"><Banner tone="error" title="The message was not sent"><p>{error}</p></Banner></div>}
      <Composer onSend={(text) => send.mutateAsync(text)} disabled={send.isPending || !t} placeholder={compact ? 'Your message' : user?.role === 'instructor' ? 'Ask about your classes' : 'Ask about the work of your unit'} />
    </section>
  )

  if (compact) return chat

  return (
    <div>
      <div className="flex flex-wrap items-center gap-3"><h1 className="text-heading-24 text-foreground">Ask the assistant</h1></div>
      <div className="mt-4 grid gap-6 xl:grid-cols-[1fr_300px]">
        {chat}
        <aside className="space-y-4" aria-label="Details">
          <TracePanel trace={trace} />
          <Card className="p-4"><h2 className="text-label-14 text-foreground">Your rights</h2>
            <dl className="mt-3 space-y-2 text-body-12">
              {([['Role', user?.unit ?? 'Staff'], ['Can read', (user?.rights?.can_read ?? []).join('. ')], ['Can change', (user?.rights?.can_change ?? []).join('. ')], ['Cannot use', (user?.rights?.cannot ?? []).join('. ') || 'Nothing is closed to your unit']] as const).map(([k, v]) => (
                <div key={k}><dt className="text-muted-foreground">{k}</dt><dd className="text-label-12 text-foreground">{v}</dd></div>))}
            </dl></Card>
        </aside>
      </div>
    </div>
  )
}

/* ---------- Audit log ---------- */
type Kind = 'all' | 'change' | 'read' | 'refused'
const kindOf = (action: string): Kind => (/^blocked\.|\.(refused|conflict|skipped)$/.test(action) ? 'refused' : action.startsWith('read.') ? 'read' : 'change')

export function AuditLog() {
  const [kind, setKind] = useState<Kind>('all')
  const [search, setSearch] = useState('')
  const q = useQuery({ queryKey: ['staff-audit'], queryFn: () => api<{ items: AuditItem[]; scope?: string }>('/staff/audit'), refetchInterval: 5000 })
  const all = q.data?.items ?? []
  const needle = search.trim().toLowerCase()
  const shown = all.filter((a) => (kind === 'all' || kindOf(a.action) === kind) && (!needle || `${a.actor} ${a.action} ${a.target} ${a.detail}`.toLowerCase().includes(needle)))
  const count = (k: Kind) => all.filter((a) => k === 'all' || kindOf(a.action) === k).length
  return (
    <div>
      <PageHeader title="Audit log" subtitle={q.data?.scope && q.data.scope !== 'All records' ? `${q.data.scope}. Every change and every refused call of your unit.` : 'Every change, every personal read and every refused call.'} />
      <div className="mt-6 flex flex-wrap items-center justify-between gap-3">
        <FilterChips<Kind> label="Filter by kind" value={kind} onChange={setKind} items={[{ key: 'all', label: 'All', count: count('all') }, { key: 'change', label: 'Changes', count: count('change') }, { key: 'read', label: 'Reads', count: count('read') }, { key: 'refused', label: 'Refused', count: count('refused') }]} />
        <input type="search" aria-label="Search the audit log" placeholder="Search name, ID or action" value={search} onChange={(e) => setSearch(e.target.value)}
          className="min-h-10 w-full rounded-md border border-border-strong bg-surface px-3 text-body-14 text-foreground placeholder:text-muted-foreground sm:w-64" />
      </div>
      <div className="mt-4">
        {q.isError ? <ErrorState error={q.error} onRetry={() => void q.refetch()} /> : !q.data ? <LoadingBlock rows={4} label="Loading the audit log" /> : q.data.items.length === 0 ? (
          <EmptyState title="The audit log is empty">Records show here when someone changes data.</EmptyState>
        ) : shown.length === 0 ? (
          <EmptyState title="No record matches">Choose another filter or clear the search.</EmptyState>
        ) : (
          <ResponsiveTable rows={shown} rowKey={(a) => a.id} columns={[
            { header: 'Time', cell: (a) => a.time }, { header: 'Who', cell: (a) => a.actor },
            { header: 'Action', cell: (a) => <code className="rounded bg-surface-muted px-1 text-body-12">{a.action}</code> },
            { header: 'Target', cell: (a) => a.target }, { header: 'Detail', cell: (a) => <span className="text-muted-foreground">{a.detail}</span> }]} />
        )}
      </div>
    </div>
  )
}

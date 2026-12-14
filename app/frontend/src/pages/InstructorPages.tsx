import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import { AssistantLink } from '../components/AssistantPopup'
import { Banner, Button, buttonClass, Dialog, EmptyState, ErrorState, LoadingBlock, PageHeader, ResponsiveTable, StatCard, StatusPill } from '../components/ui'
import { api, ApiError } from '../lib/api'
import { thb } from '../lib/format'

type Status = 'ok' | 'limit' | 'below'
const tone = (s: Status) => (s === 'below' ? 'destructive' : s === 'limit' ? 'warning' : 'success') as 'destructive' | 'warning' | 'success'

interface ClassCard { code: string; title: string; day: string; weekday: number; start: string; end: string; room: string; students: number; held: number; average: number | null; below: number; limit: number }
interface Overview { today: string; classes: ClassCard[]; next_class: (ClassCard & { when: string }) | null; advisees: number; below: number; limit: number; advisee_flags: number }

/* ---------- My classes ---------- */
export function InstructorHome() {
  const q = useQuery({ queryKey: ['instructor-overview'], queryFn: () => api<Overview>('/instructor/overview'), refetchInterval: 8000 })
  const o = q.data
  return (
    <div>
      <PageHeader title="My classes" subtitle={o ? `${o.today}. Your classes, their attendance and your advisees.` : 'Your classes, their attendance and your advisees.'}
        action={<AssistantLink to="/instructor/assistant" className={buttonClass('accent')}>Ask the assistant</AssistantLink>} />
      {q.isError ? <div className="mt-6"><ErrorState error={q.error} onRetry={() => void q.refetch()} /></div> : !o ? <div className="mt-6"><LoadingBlock rows={3} label="Loading your classes" /></div> : (
        <>
          <div className="mt-6 grid grid-cols-2 gap-3 md:grid-cols-4 md:gap-4">
            <StatCard tone="primary" label="Next class" value={o.next_class ? `${o.next_class.when} ${o.next_class.start}` : 'None'} note={o.next_class ? `${o.next_class.code} ${o.next_class.title}, ${o.next_class.room}` : 'No class this week'} />
            <StatCard label="Below 80 percent" value={String(o.below)} note={o.below > 0 ? 'Cannot take the final exam' : 'Nobody is below the rule'} />
            <StatCard label="At the limit" value={String(o.limit)} note="One more absence is too many" />
            <StatCard to="/instructor/advisees" label="My advisees" value={String(o.advisees)} note={o.advisee_flags > 0 ? `${o.advisee_flags} with an attendance flag` : 'No flag'} />
          </div>
          <h2 className="mt-8 text-heading-20 text-foreground">Classes</h2>
          {o.classes.length === 0 ? <div className="mt-3"><EmptyState title="You teach no class">Classes show here when the Registrar assigns them.</EmptyState></div> : (
            <ul className="mt-3 grid gap-4 md:grid-cols-2">
              {o.classes.map((c) => (
                <li key={c.code}>
                  <Link to={`/instructor/classes/${c.code}`} className="card-enter card-interactive block rounded-lg border border-border bg-surface p-5 shadow-sm">
                    <div className="flex items-start justify-between gap-3">
                      <div><p className="text-label-16 text-foreground">{c.code} {c.title}</p><p className="mt-1 text-body-14 text-muted-foreground">{c.day} {c.start} to {c.end}, {c.room}</p></div>
                      <span className="text-heading-24 text-foreground">{c.average ?? 0}%</span>
                    </div>
                    <p className="mt-1 text-body-12 text-muted-foreground">Average attendance of {c.students} students, {c.held} classes held</p>
                    <div className="mt-3 flex flex-wrap gap-2">
                      {c.below > 0 && <StatusPill tone="destructive">{c.below} below 80 percent</StatusPill>}
                      {c.limit > 0 && <StatusPill tone="warning">{c.limit} at the limit</StatusPill>}
                      {c.below === 0 && c.limit === 0 && <StatusPill tone="success">Everyone is on track</StatusPill>}
                    </div>
                  </Link>
                </li>
              ))}
            </ul>
          )}
        </>
      )}
    </div>
  )
}

/* ---------- One class ---------- */
interface RosterRow { id: string; name: string; student_no: string; held: number; present: number; missed: number; percent: number; status: Status; status_text: string; missed_dates: string[] }
interface ClassDetail extends ClassCard { roster: RosterRow[]; rule: string; sessions: string[] }

const shortDate = (iso: string) => new Date(iso + 'T00:00:00').toLocaleDateString('en-GB', { day: 'numeric', month: 'short' })

export function InstructorClass() {
  const { code = '' } = useParams()
  const qc = useQueryClient()
  const [asking, setAsking] = useState(false)
  const [done, setDone] = useState<{ sent: string[]; skipped: string[] } | null>(null)
  const q = useQuery({ queryKey: ['instructor-class', code], queryFn: () => api<ClassDetail>(`/instructor/classes/${code}`) })
  const warn = useMutation({
    mutationFn: () => api<{ sent: string[]; skipped: string[] }>(`/instructor/classes/${code}/warn`, { method: 'POST' }),
    onSuccess: (r) => { setDone(r); setAsking(false); void qc.invalidateQueries({ queryKey: ['instructor-class', code] }) },
  })
  const c = q.data
  const risk = c?.roster.filter((r) => r.status !== 'ok') ?? []
  if (q.isError) return <ErrorState error={q.error} onRetry={() => void q.refetch()} />
  if (!c) return <LoadingBlock rows={4} label="Loading the class" />
  return (
    <div>
      <PageHeader title={`${c.code} ${c.title}`} subtitle={`${c.day} ${c.start} to ${c.end}, ${c.room}. ${c.students} students, ${c.held} classes held.`}
        action={<Button disabled={risk.length === 0} onClick={() => { setDone(null); warn.reset(); setAsking(true) }}>Send absence warning{risk.length > 0 ? ` (${risk.length})` : ''}</Button>} />
      <p className="mt-2 text-body-14 text-muted-foreground">{c.rule}</p>
      {done && (
        <div className="mt-4"><Banner tone="success" title={done.sent.length > 0 ? `${done.sent.length} warning${done.sent.length === 1 ? '' : 's'} sent` : 'Nobody got a new warning'}>
          <p>{done.sent.length > 0 && `Sent to ${done.sent.join(', ')}. `}{done.skipped.length > 0 && `${done.skipped.join(', ')} already got this warning today.`}</p></Banner></div>
      )}
      <div className="mt-6 grid grid-cols-2 gap-3 md:grid-cols-4 md:gap-4">
        <StatCard label="Average attendance" value={`${c.average ?? 0}%`} note={`${c.held} classes held`} />
        <StatCard label="Below 80 percent" value={String(c.below)} note="Cannot take the final exam" />
        <StatCard label="At the limit" value={String(c.limit)} note="One more absence is too many" />
        <StatCard label="Students" value={String(c.students)} note="In this class" />
      </div>
      <div className="mt-6">
        <ResponsiveTable rows={c.roster} rowKey={(r) => r.id} columns={[
          { header: 'Student', cell: (r) => <span className="text-foreground">{r.name}<span className="ml-2 text-muted-foreground">{r.student_no}</span></span> },
          { header: 'Attended', cell: (r) => `${r.present} of ${r.held}` },
          { header: 'Percent', cell: (r) => `${r.percent}%` },
          { header: 'Status', cell: (r) => <StatusPill tone={tone(r.status)}>{r.status_text}</StatusPill> },
          { header: 'Missed', cell: (r) => <span className="text-muted-foreground">{r.missed_dates.length ? r.missed_dates.map(shortDate).join(', ') : 'None'}</span> }]} />
      </div>
      <Dialog open={asking} title="Send the absence warning?" onClose={() => setAsking(false)} actions={<>
        <Button variant="outline" data-autofocus onClick={() => setAsking(false)}>Cancel</Button>
        <Button disabled={warn.isPending} onClick={() => warn.mutate()}>Send {risk.length} warning{risk.length === 1 ? '' : 's'}</Button></>}>
        <p>Each student at the limit or below 80 percent gets a message with their own numbers in their notifications: {risk.map((r) => r.name).join(', ')}.</p>
        {warn.isError && <p className="mt-2 text-destructive-subtle-foreground" role="alert">{warn.error instanceof ApiError ? warn.error.message : 'The warning was not sent. Try again.'}</p>}
      </Dialog>
    </div>
  )
}

/* ---------- Advisees ---------- */
interface AdviseeRow { id: string; name: string; student_no: string; program: string; year: number; gpa: number | null; credits: number; required: number; owes: number; open_requests: number; flags: string[] }

export function InstructorAdvisees() {
  const q = useQuery({ queryKey: ['instructor-advisees'], queryFn: () => api<{ items: AdviseeRow[] }>('/instructor/advisees') })
  const items = q.data?.items ?? []
  return (
    <div>
      <PageHeader title="My advisees" subtitle="Grades, fees, requests and attendance of the students you advise." action={<AssistantLink to="/instructor/assistant" className={buttonClass('accent')}>Ask the assistant</AssistantLink>} />
      <div className="mt-6">
        {q.isError ? <ErrorState error={q.error} onRetry={() => void q.refetch()} /> : !q.data ? <LoadingBlock rows={4} label="Loading your advisees" /> : items.length === 0 ? (
          <EmptyState title="You advise nobody">Advisees show here when the faculty assigns them.</EmptyState>
        ) : (
          <ResponsiveTable rows={items} rowKey={(r) => r.id} columns={[
            { header: 'Student', cell: (r) => <span className="text-foreground">{r.name}<span className="ml-2 text-muted-foreground">{r.student_no}</span></span> },
            { header: 'Program', cell: (r) => `${r.program}, year ${r.year}` },
            { header: 'Grades', cell: (r) => r.gpa === null ? <span className="text-muted-foreground">No grade yet</span> : `GPA ${r.gpa.toFixed(2)}, ${r.credits} of ${r.required} credits` },
            { header: 'Fees', cell: (r) => r.owes > 0 ? <StatusPill tone="warning">Owes {thb(r.owes)}</StatusPill> : <StatusPill tone="success">Paid</StatusPill> },
            { header: 'Requests', cell: (r) => <span className="text-muted-foreground">{r.open_requests === 0 ? 'None open' : `${r.open_requests} open`}</span> },
            { header: 'Attendance', cell: (r) => r.flags.length === 0 ? <StatusPill tone="success">On track</StatusPill> : <span className="flex flex-wrap gap-1">{r.flags.map((f) => <StatusPill key={f} tone={f.includes('below') ? 'destructive' : 'warning'}>{f}</StatusPill>)}</span> }]} />
        )}
      </div>
    </div>
  )
}

import { useQuery } from '@tanstack/react-query'
import { BookOpen, CalendarPlus, CheckCircle2, CreditCard, FileText } from 'lucide-react'
import { Link } from 'react-router-dom'
import { useState } from 'react'
import { MessageCircle, X } from 'lucide-react'
import { useAuth } from '../lib/auth'
import { buttonClass, Card, ErrorState, LoadingBlock, ResponsiveTable, Skeleton, StatCard, StatusPill, type Tone } from '../components/ui'
import { api } from '../lib/api'
import { thb } from '../lib/format'
import { AssistantLink } from '../components/AssistantPopup'
import type { Dashboard as DashboardData } from '../lib/types'

export const REQUEST_TONE: Record<string, Tone> = { submitted: 'info', under_review: 'warning', ready: 'success', collected: 'neutral' }
export const BOOKING_TONE: Record<string, Tone> = { confirmed: 'success', cancelled: 'neutral', completed: 'neutral' }
export const BOOKING_LABEL: Record<string, string> = { confirmed: 'Confirmed', cancelled: 'Cancelled', completed: 'Completed' }

const ACTIONS = [
  { to: '/bookings/new', label: 'Book a study room', icon: CalendarPlus, assistant: false },
  { to: '/assistant', label: 'Request a document', icon: FileText, assistant: true },
  { to: '/fees', label: 'Pay tuition fees', icon: CreditCard, assistant: false },
  { to: '/library', label: 'Search the library', icon: BookOpen, assistant: false },
]
const actionClass = 'card-interactive flex items-center gap-3 rounded-lg border border-border bg-surface p-3 text-label-14 text-foreground hover:border-primary sm:p-4'

function QuickActions() {
  return (
    <section aria-label="Quick actions" className="mt-6 grid grid-cols-2 gap-3 lg:grid-cols-4">
      {ACTIONS.map((a) => {
        const inner = <><span aria-hidden className="grid size-9 shrink-0 place-items-center rounded-md bg-primary-subtle text-primary-subtle-foreground"><a.icon className="size-5" /></span><span>{a.label}</span></>
        return a.assistant
          ? <AssistantLink key={a.to} to={a.to} className={actionClass}>{inner}</AssistantLink>
          : <Link key={a.to} to={a.to} className={actionClass}>{inner}</Link>
      })}
    </section>
  )
}

const TRY = ['I need a study room for my group on Thursday afternoon', 'How much do I still owe this semester?', 'What happens if I miss too many classes?']

/** A first visit tip. It names three things to ask. A student hides it once, and the choice stays on this device. */
function TryAsking() {
  const { user } = useAuth()
  const key = `thales-tip-${user?.id ?? 'guest'}`
  const [hidden, setHidden] = useState(() => localStorage.getItem(key) === '1')
  if (hidden) return null
  const hide = () => { localStorage.setItem(key, '1'); setHidden(true) }
  return (
    <section aria-labelledby="try-title" className="card-enter mt-6 rounded-lg border border-border bg-primary-subtle p-4 sm:p-6">
      <div className="flex items-start justify-between gap-3">
        <div className="flex items-center gap-3">
          <span aria-hidden className="grid size-9 shrink-0 place-items-center rounded-md bg-surface text-primary"><MessageCircle className="size-5" /></span>
          <div>
            <h2 id="try-title" className="text-label-16 text-foreground">Try asking the assistant</h2>
            <p className="text-body-14 text-muted-foreground">It books, requests and answers from the handbook. It asks for your yes before it changes anything.</p>
          </div>
        </div>
        <button type="button" onClick={hide} aria-label="Hide this tip" className="grid size-11 shrink-0 place-items-center rounded-md text-foreground hover:bg-surface"><X className="size-5" /></button>
      </div>
      <ul className="mt-4 flex flex-wrap gap-2">
        {TRY.map((s) => <li key={s} className="rounded-full border border-border-strong bg-surface px-3 py-1 text-body-14 text-foreground">“{s}”</li>)}
      </ul>
      <div className="mt-4"><AssistantLink to="/assistant" onClick={hide} className={buttonClass('primary')}>Open the assistant</AssistantLink></div>
    </section>
  )
}

/** The things that need the student now: money that is due and a document that waits at the Registrar. */
function Attention({ d }: { d: DashboardData }) {
  const ready = d.requests.filter((r) => r.status === 'ready')
  const rows = [
    ...(d.balance.amount > 0 ? [{ key: 'fees', icon: CreditCard, text: `${thb(d.balance.amount)} to pay. ${d.balance.note}.`, to: '/fees', link: 'Pay now' }] : []),
    ...ready.map((r) => ({ key: r.id, icon: CheckCircle2, text: `${r.type} is ready. Collect it at the Registrar.`, to: `/requests/${r.id}`, link: 'See request' })),
  ]
  if (rows.length === 0) return null
  return (
    <section aria-labelledby="attention-title" className="card-enter mt-6 rounded-lg border border-border bg-surface shadow-sm">
      <h2 id="attention-title" className="px-4 pt-4 text-label-14 text-foreground sm:px-6">Needs your attention</h2>
      <ul className="divide-y divide-border px-4 pb-1 sm:px-6">
        {rows.map((r) => (
          <li key={r.key} className="flex flex-wrap items-center gap-x-3 gap-y-1 py-3">
            <span aria-hidden className="grid size-8 shrink-0 place-items-center rounded-full bg-warning-subtle text-warning-subtle-foreground"><r.icon className="size-4" /></span>
            <span className="min-w-0 flex-1 text-body-14 text-foreground">{r.text}</span>
            <Link to={r.to} className="text-label-14 text-primary underline-offset-4 hover:underline">{r.link}</Link>
          </li>
        ))}
      </ul>
    </section>
  )
}

export default function Dashboard() {
  const q = useQuery({ queryKey: ['dashboard'], queryFn: () => api<DashboardData>('/dashboard') })
  if (q.isError) return <ErrorState error={q.error} onRetry={() => void q.refetch()} />
  if (!q.data) {
    return (
      <div aria-busy="true">
        <Skeleton className="h-10 w-96" />
        <div className="mt-8 grid grid-cols-2 gap-3 md:grid-cols-3 md:gap-4">{Array.from({ length: 6 }, (_, i) => <Skeleton key={i} className="h-32" />)}</div>
        <div className="mt-8"><LoadingBlock rows={3} label="Loading your dashboard" /></div>
      </div>
    )
  }
  const d = q.data
  return (
    <div>
      <h1 className="text-heading-32 text-foreground md:text-heading-40">{d.greeting}, {d.name}</h1>
      <p className="mt-1 text-body-16 text-muted-foreground">{d.today}. Here is what is happening with your studies.</p>

      <Attention d={d} />

      <TryAsking />

      <QuickActions />

      <div className="mt-6 grid grid-cols-2 gap-3 md:grid-cols-3 md:gap-4">
        <StatCard tone="primary" to="/fees" label="Outstanding balance" value={thb(d.balance.amount)} note={d.balance.note} />
        <StatCard to="/requests" label="Open requests" value={String(d.open_requests.count)} note={d.open_requests.note} />
        <StatCard to="/bookings" label="Next booking" value={d.next_booking.title} note={d.next_booking.note} />
        <StatCard to="/studies" label="Next class" value={d.next_class.title} note={d.next_class.note} />
        <StatCard to="/studies?tab=grades" label="Grade point average" value={d.gpa.title} note={d.gpa.note} />
        <StatCard to="/library" label="Library loans" value={d.loans.title} note={d.loans.note} />
      </div>

      <Card className="mt-8">
        <div className="flex items-center justify-between px-6 pt-5"><h2 className="text-heading-20 text-foreground">My requests</h2><Link to="/requests" className="text-label-14 text-foreground underline-offset-4 hover:underline">View all</Link></div>
        <div className="p-4">
          <ResponsiveTable rows={d.requests} rowKey={(r) => r.id} columns={[
            { header: 'Reference', cell: (r) => <Link to={`/requests/${r.id}`} className="text-primary underline-offset-4 hover:underline">{r.id}</Link> }, { header: 'Type', cell: (r) => r.type }, { header: 'Submitted', cell: (r) => r.submitted },
            { header: 'Status', cell: (r) => <StatusPill tone={REQUEST_TONE[r.status] ?? 'neutral'}>{r.status_label}</StatusPill> }]} />
        </div>
      </Card>

      <Card className="mt-6">
        <div className="flex items-center justify-between px-6 pt-5"><h2 className="text-heading-20 text-foreground">Upcoming bookings</h2><Link to="/bookings" className="text-label-14 text-foreground underline-offset-4 hover:underline">View all</Link></div>
        <div className="p-4">
          {d.bookings.length === 0 ? (
            <p className="px-2 py-4 text-body-14 text-muted-foreground">You have no upcoming booking. <AssistantLink to="/assistant" className="text-primary underline">Ask the assistant to book a room.</AssistantLink></p>
          ) : (
            <ResponsiveTable rows={d.bookings} rowKey={(b) => b.id} columns={[
              { header: 'Room', cell: (b) => <Link to={`/bookings/${b.id}`} className="text-primary underline-offset-4 hover:underline">{b.room}</Link> },
              { header: 'Date', cell: (b) => `${b.weekday.slice(0, 3)} ${b.date}` }, { header: 'Time', cell: (b) => b.time }, { header: 'People', cell: (b) => b.people },
              { header: 'Status', cell: (b) => <StatusPill tone={BOOKING_TONE[b.status]}>{BOOKING_LABEL[b.status]}</StatusPill> }]} />
          )}
        </div>
      </Card>
    </div>
  )
}

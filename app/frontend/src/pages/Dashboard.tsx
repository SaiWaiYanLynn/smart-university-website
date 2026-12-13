import { useQuery } from '@tanstack/react-query'
import { Link } from 'react-router-dom'
import { Card, ErrorState, LoadingBlock, ResponsiveTable, Skeleton, StatCard, StatusPill, type Tone } from '../components/ui'
import { api } from '../lib/api'
import { thb } from '../lib/format'
import { AssistantLink } from '../components/AssistantPopup'
import type { Dashboard as DashboardData } from '../lib/types'

export const REQUEST_TONE: Record<string, Tone> = { submitted: 'info', under_review: 'warning', ready: 'success', collected: 'neutral' }
export const BOOKING_TONE: Record<string, Tone> = { confirmed: 'success', cancelled: 'neutral', completed: 'neutral' }
export const BOOKING_LABEL: Record<string, string> = { confirmed: 'Confirmed', cancelled: 'Cancelled', completed: 'Completed' }

export default function Dashboard() {
  const q = useQuery({ queryKey: ['dashboard'], queryFn: () => api<DashboardData>('/dashboard') })
  if (q.isError) return <ErrorState error={q.error} onRetry={() => void q.refetch()} />
  if (!q.data) {
    return (
      <div aria-busy="true">
        <Skeleton className="h-10 w-96" />
        <div className="mt-8 grid gap-4 md:grid-cols-3">{Array.from({ length: 6 }, (_, i) => <Skeleton key={i} className="h-32" />)}</div>
        <div className="mt-8"><LoadingBlock rows={3} label="Loading your dashboard" /></div>
      </div>
    )
  }
  const d = q.data
  return (
    <div>
      <h1 className="text-heading-32 text-foreground md:text-heading-40">{d.greeting}, {d.name}</h1>
      <p className="mt-1 text-body-16 text-muted-foreground">{d.today}. Here is what is happening with your studies.</p>

      <div className="mt-8 grid gap-4 md:grid-cols-3">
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

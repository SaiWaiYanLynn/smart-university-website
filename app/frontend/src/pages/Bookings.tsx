import { useQuery } from '@tanstack/react-query'
import { Plus } from 'lucide-react'
import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { Banner, buttonClass, EmptyState, ErrorState, FilterChips, LoadingBlock, PageHeader, StatusPill, TableWrap, Td, Th } from '../components/ui'
import { api } from '../lib/api'
import type { Booking } from '../lib/types'
import { BOOKING_LABEL, BOOKING_TONE } from './Dashboard'

type Tab = 'all' | 'upcoming' | 'past' | 'cancelled'
interface Res { items: Booking[]; counts: Record<Tab, number> }

export default function Bookings() {
  const [tab, setTab] = useState<Tab>('all')
  const navigate = useNavigate()
  const q = useQuery({ queryKey: ['bookings', tab], queryFn: () => api<Res>(`/bookings?tab=${tab}`) })
  const c = q.data?.counts
  return (
    <div>
      <PageHeader title="My bookings" subtitle="Study rooms you reserved."
        action={<Link to="/assistant" className={buttonClass('primary')}><Plus className="size-4" aria-hidden />New booking</Link>} />
      <div className="mt-6">
        <FilterChips<Tab> label="Filter bookings" value={tab} onChange={setTab} items={[
          { key: 'all', label: 'All', count: c?.all }, { key: 'upcoming', label: 'Upcoming', count: c?.upcoming },
          { key: 'past', label: 'Past', count: c?.past }, { key: 'cancelled', label: 'Cancelled', count: c?.cancelled }]} />
      </div>
      <div className="mt-4">
        {q.isError ? <ErrorState error={q.error} onRetry={() => void q.refetch()} /> : !q.data ? <LoadingBlock rows={3} label="Loading your bookings" /> : q.data.items.length === 0 ? (
          <EmptyState title="No bookings here">Nothing matches this filter. <Link to="/assistant" className="text-primary underline">Ask the assistant to book a room.</Link></EmptyState>
        ) : (
          <TableWrap>
            <thead><tr><Th>Room</Th><Th>Date</Th><Th>Time</Th><Th>People</Th><Th>Status</Th></tr></thead>
            <tbody>
              {q.data.items.map((b) => (
                <tr key={b.id} className="cursor-pointer hover:bg-surface-muted" onClick={() => navigate(`/bookings/${b.id}`)}>
                  <Td><Link to={`/bookings/${b.id}`} className="text-primary underline-offset-4 hover:underline" onClick={(e) => e.stopPropagation()}>{b.room}</Link></Td>
                  <Td>{b.weekday.slice(0, 3)} {b.date} 2026</Td><Td>{b.time}</Td><Td>{b.people}</Td>
                  <Td><StatusPill tone={BOOKING_TONE[b.status]}>{BOOKING_LABEL[b.status]}</StatusPill></Td>
                </tr>
              ))}
            </tbody>
          </TableWrap>
        )}
      </div>
      <Banner tone="info" title="You can cancel up to 2 hours before the start time" className="mt-6">After that the booking stays and the room is held for your group.</Banner>
    </div>
  )
}

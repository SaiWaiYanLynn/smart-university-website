import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { CalendarPlus } from 'lucide-react'
import { useState } from 'react'
import { useParams } from 'react-router-dom'
import { Banner, Button, Card, Dialog, ErrorState, LoadingBlock, StatusPill } from '../components/ui'
import { api, ApiError } from '../lib/api'
import { stamp } from '../lib/format'
import { downloadIcs, makeIcs } from '../lib/ics'
import type { Booking } from '../lib/types'
import { BOOKING_LABEL, BOOKING_TONE } from './Dashboard'

export default function BookingDetail() {
  const { id } = useParams()
  const qc = useQueryClient()
  const [open, setOpen] = useState(false)
  const q = useQuery({ queryKey: ['booking', id], queryFn: () => api<Booking>(`/bookings/${id}`) })
  const cancel = useMutation({
    mutationFn: () => api<Booking>(`/bookings/${id}/cancel`, { method: 'POST' }),
    onSuccess: async () => { setOpen(false); await Promise.all([qc.invalidateQueries({ queryKey: ['booking', id] }), qc.invalidateQueries({ queryKey: ['bookings'] }), qc.invalidateQueries({ queryKey: ['dashboard'] })]) },
  })
  if (q.isError) return <ErrorState error={q.error} onRetry={() => void q.refetch()} />
  if (!q.data) return <LoadingBlock rows={4} label="Loading the booking" />
  const b = q.data
  const rows: [string, string][] = [['Room', b.room], ['Place', b.place], ['Date', `${b.weekday} ${b.date} ${b.year}`], ['Time', b.time], ['People', String(b.people)], ['Access code', b.access_code], ['Booked', stamp(b.booked_at)], ['Reference', b.reference]]
  const errorText = cancel.error instanceof ApiError ? cancel.error.message : null
  return (
    <div>
      <div className="flex flex-wrap items-center gap-3"><h1 className="text-heading-32 text-foreground">{b.room}</h1><StatusPill tone={BOOKING_TONE[b.status]}>{BOOKING_LABEL[b.status]}</StatusPill></div>

      <div className="mt-6 grid gap-6 lg:grid-cols-[2fr_1fr]">
        <div className="space-y-6">
          <Card className="p-6">
            <h2 className="text-heading-20 text-foreground">Booking details</h2>
            <dl className="mt-4 grid grid-cols-[120px_1fr] gap-y-3 text-body-14">
              {rows.map(([k, v]) => (<div key={k} className="contents"><dt className="text-muted-foreground">{k}</dt><dd className="text-label-14 text-foreground">{v}</dd></div>))}
            </dl>
          </Card>
          <Card className="p-6">
            <h2 className="text-heading-20 text-foreground">Activity</h2>
            <ul className="mt-4 space-y-3 text-body-14">
              <li><p className="text-body-12 text-muted-foreground">Booked {b.channel}</p><p className="text-foreground">{stamp(b.booked_at)}</p></li>
              {b.status === 'cancelled' && <li><p className="text-body-12 text-muted-foreground">Cancelled by you</p><p className="text-foreground">The room is open for others.</p></li>}
            </ul>
          </Card>
        </div>
        <div className="h-fit space-y-6">
        {b.status === 'confirmed' && (
          <Card className="p-6">
            <h2 className="text-heading-20 text-foreground">Add to your calendar</h2>
            <p className="mt-2 text-body-12 text-muted-foreground">Download a calendar file. It opens in Apple, Google and Outlook calendars.</p>
            <Button variant="outline" className="mt-4 w-full" onClick={() => downloadIcs(`${b.reference}.ics`, makeIcs({ uid: b.reference, title: `Study room ${b.room}`, day: b.start_at.slice(0, 10), start: b.start, end: b.end, place: `${b.room}, ${b.place}`, note: `Access code ${b.access_code}. Reference ${b.reference}.` }))}>
              <CalendarPlus className="size-4" aria-hidden />Add to calendar
            </Button>
          </Card>
        )}
        <Card className="h-fit p-6">
          <h2 className="text-heading-20 text-foreground">Cancel your booking</h2>
          <p className="mt-2 text-body-12 text-muted-foreground">You can cancel up to 2 hours before it starts. After that the room is held for your group.</p>
          {errorText && <Banner tone="error" title="The booking was not cancelled" className="mt-4"><p>{errorText}</p></Banner>}
          <Button variant="destructive" className="mt-4 w-full" disabled={b.status !== 'confirmed'} onClick={() => { cancel.reset(); setOpen(true) }}>Cancel booking</Button>
          {b.status !== 'confirmed' && <p className="mt-2 text-body-12 text-muted-foreground">This booking is {BOOKING_LABEL[b.status].toLowerCase()}.</p>}
        </Card>
        </div>
      </div>

      <Dialog open={open} title="Cancel this booking?" onClose={() => setOpen(false)}
        actions={<>
          <Button variant="outline" data-autofocus onClick={() => setOpen(false)}>Keep booking</Button>
          <Button variant="destructive" disabled={cancel.isPending} onClick={() => cancel.mutate()}>{cancel.isPending ? 'Cancelling' : 'Cancel booking'}</Button>
        </>}>
        <p>{b.room}, {b.weekday} {b.date}, {b.time}. The room is free for others after you cancel.</p>
        {errorText && <p role="alert" className="mt-3 text-destructive">{errorText}</p>}
      </Dialog>
    </div>
  )
}

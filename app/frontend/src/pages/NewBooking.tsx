import { keepPreviousData, useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import clsx from 'clsx'
import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { Banner, Button, Card, Dialog, ErrorState, FilterChips, LoadingBlock, PageHeader } from '../components/ui'
import { api, ApiError } from '../lib/api'
import type { Booking, RoomDay } from '../lib/types'

type Room = RoomDay['rooms'][number]
type Slot = Room['slots'][number]
const WHY: Record<Slot['state'], string> = { free: 'Free', booked: 'Booked', mine: 'Yours', past: 'Started', clash: 'You have a room then' }

export default function NewBooking() {
  const qc = useQueryClient()
  const navigate = useNavigate()
  const [date, setDate] = useState('')
  const [people, setPeople] = useState(4)
  const [chosen, setChosen] = useState<{ room: Room; slot: Slot } | null>(null)
  const q = useQuery({ queryKey: ['rooms', date], queryFn: () => api<RoomDay>(`/rooms?date=${date}`), placeholderData: keepPreviousData, refetchInterval: 10000 })
  const book = useMutation({
    mutationFn: (slot_id: number) => api<Booking>('/bookings', { method: 'POST', body: { slot_id, people } }),
    onSuccess: async (b) => {
      await Promise.all(['bookings', 'dashboard', 'notifications', 'rooms'].map((k) => qc.invalidateQueries({ queryKey: [k] })))
      navigate(`/bookings/${b.id}`)
    },
    onError: async () => { setChosen(null); await qc.invalidateQueries({ queryKey: ['rooms'] }) },
  })
  if (q.isError) return <ErrorState error={q.error} onRetry={() => void q.refetch()} />
  if (!q.data) return <LoadingBlock rows={4} label="Loading the rooms" />
  const v = q.data
  const label = v.days.find((d) => d.date === v.date)?.label ?? ''
  return (
    <div>
      <p className="text-body-14 text-muted-foreground"><Link to="/bookings" className="hover:underline">My bookings</Link> / New booking</p>
      <div className="mt-2"><PageHeader title="Book a study room" subtitle="Choose a day and the size of your group, then a free time. Each slot is two hours." /></div>

      <div className="mt-6 flex flex-wrap items-end justify-between gap-4">
        <div>
          <p className="mb-2 text-label-14 text-foreground">Day</p>
          <FilterChips<string> label="Choose a day" value={v.date} onChange={(d) => { book.reset(); setDate(d) }} items={v.days.map((d) => ({ key: d.date, label: d.label }))} />
        </div>
        <label className="text-label-14 text-foreground">People
          <select value={people} onChange={(e) => { book.reset(); setPeople(Number(e.target.value)) }} className="mt-2 block min-h-10 w-28 rounded-md border border-border-strong bg-surface px-3 text-body-14 text-foreground">
            {Array.from({ length: 12 }, (_, i) => i + 1).map((n) => <option key={n} value={n}>{n}</option>)}
          </select>
        </label>
      </div>

      {book.isError && <Banner tone="error" title="The room was not booked" className="mt-4"><p>{book.error instanceof ApiError ? book.error.message : 'Try again.'}</p></Banner>}

      <ul className="mt-4 space-y-3">
        {v.rooms.map((room) => {
          const small = people > room.capacity
          return (
            <li key={room.id}>
              <Card className="p-4">
                <div className="flex flex-wrap items-baseline justify-between gap-2">
                  <h2 className="text-label-16 text-foreground">{room.name}</h2>
                  <p className="text-body-14 text-muted-foreground">{room.place}. Up to {room.capacity} people.</p>
                </div>
                {small ? <p className="mt-3 text-body-14 text-muted-foreground">Too small for {people} people.</p> : (
                  <div className="mt-3 grid grid-cols-2 gap-2 sm:grid-cols-4">
                    {room.slots.map((s) => (
                      <button key={s.slot_id} type="button" disabled={s.state !== 'free'}
                        onClick={() => { book.reset(); setChosen({ room, slot: s }) }}
                        className={clsx('rounded-md border px-3 py-2 text-left transition-colors', s.state === 'free' ? 'border-border-strong bg-surface hover:border-primary hover:bg-primary-subtle' : s.state === 'mine' ? 'border-primary bg-primary-subtle' : 'border-border bg-surface-muted')}>
                        <span className={clsx('block text-label-14', s.state === 'free' || s.state === 'mine' ? 'text-foreground' : 'text-muted-foreground')}>{s.start} to {s.end}</span>
                        <span className="block text-body-12 text-muted-foreground">{WHY[s.state]}</span>
                        <span className="sr-only">, {room.name}</span>
                      </button>
                    ))}
                  </div>
                )}
              </Card>
            </li>
          )
        })}
      </ul>

      <Dialog open={chosen !== null} title="Book this room?" onClose={() => setChosen(null)}
        actions={<>
          <Button variant="outline" data-autofocus onClick={() => setChosen(null)}>Not now</Button>
          <Button disabled={book.isPending} onClick={() => chosen && book.mutate(chosen.slot.slot_id)}>Confirm booking</Button>
        </>}>
        <p>{chosen?.room.name}, {label}, {chosen?.slot.start} to {chosen?.slot.end}, for {people} {people === 1 ? 'person' : 'people'}.</p>
      </Dialog>
    </div>
  )
}

import { useQuery } from '@tanstack/react-query'
import clsx from 'clsx'
import { useSearchParams } from 'react-router-dom'
import { Card, EmptyState, ErrorState, FilterChips, LoadingBlock, PageHeader, ResponsiveTable, StatCard, StatusPill } from '../components/ui'
import { api } from '../lib/api'
import type { Studies as StudiesData } from '../lib/types'

const DAYS = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday']
type Tab = 'timetable' | 'grades'

function Timetable({ s }: { s: StudiesData }) {
  if (s.timetable.length === 0) return <EmptyState title="No class in your timetable">Your classes show here after registration.</EmptyState>
  return (
    <ul className="space-y-3">
      {DAYS.map((day, i) => (
        <li key={day}>
          <Card className={clsx('flex flex-col gap-2 p-4 sm:flex-row sm:gap-6', i === s.today && 'border-primary')}>
            <h2 className="w-32 shrink-0 text-label-16 text-foreground">{day}{i === s.today && <span className="ml-2"><StatusPill tone="info">Today</StatusPill></span>}</h2>
            <ul className="min-w-0 flex-1 space-y-2">
              {s.timetable.filter((c) => c.weekday === i).map((c) => (
                <li key={c.code} className="flex flex-wrap items-baseline gap-x-4 gap-y-1">
                  <span className="w-28 text-label-14 text-foreground">{c.start} to {c.end}</span>
                  <span className="text-body-14 text-foreground">{c.code} {c.title}</span>
                  <span className="text-body-14 text-muted-foreground">{c.room}, {c.teacher}</span>
                </li>
              ))}
              {!s.timetable.some((c) => c.weekday === i) && <li className="text-body-14 text-muted-foreground">No class</li>}
            </ul>
          </Card>
        </li>
      ))}
    </ul>
  )
}

function Grades({ s }: { s: StudiesData }) {
  if (s.gpa === null) return <EmptyState title="No grade yet">Grades show here after the Registrar publishes them.</EmptyState>
  return (
    <div className="space-y-8">
      <div className="grid gap-4 md:grid-cols-3">
        <StatCard tone="primary" label="Grade point average" value={s.gpa.toFixed(2)} note="All semesters" />
        <StatCard label="Credits earned" value={`${s.credits} of ${s.required}`} note={`${s.required - s.credits} credits left`} />
        <StatCard label="This semester" value={`${s.timetable.length} courses`} note={`${s.semester}, in progress`} />
      </div>
      {s.semesters.map((sem) => (
        <section key={sem.name}>
          <h2 className="mb-3 text-heading-20 text-foreground">{sem.name} <span className="text-body-14 text-muted-foreground">Average {sem.gpa.toFixed(2)}</span></h2>
          <ResponsiveTable rows={sem.courses} rowKey={(c) => c.code} columns={[
            { header: 'Course', cell: (c) => `${c.code} ${c.title}` }, { header: 'Credits', cell: (c) => c.credits, className: 'w-28' },
            { header: 'Grade', cell: (c) => c.grade === 'F' ? <StatusPill tone="destructive">F</StatusPill> : c.grade, className: 'w-28' }]} />
        </section>
      ))}
      <p className="text-body-14 text-muted-foreground">A retake replaces the earlier grade in the average. A failed course earns no credit.</p>
    </div>
  )
}

export default function Studies() {
  const [params, setParams] = useSearchParams()
  const tab: Tab = params.get('tab') === 'grades' ? 'grades' : 'timetable'
  const q = useQuery({ queryKey: ['studies'], queryFn: () => api<StudiesData>('/studies') })
  if (q.isError) return <ErrorState error={q.error} onRetry={() => void q.refetch()} />
  if (!q.data) return <LoadingBlock rows={5} label="Loading your studies" />
  const s = q.data
  return (
    <div>
      <PageHeader title="Studies" subtitle={s.next ? `Next class: ${s.next.code} ${s.next.title}, ${s.next.when} ${s.next.start}, ${s.next.room}.` : s.semester} />
      <div className="mt-6"><FilterChips<Tab> label="Choose a view" value={tab} onChange={(k) => setParams(k === 'grades' ? { tab: 'grades' } : {}, { replace: true })} items={[{ key: 'timetable', label: 'Timetable' }, { key: 'grades', label: 'Grades' }]} /></div>
      <div className="mt-4">{tab === 'grades' ? <Grades s={s} /> : <Timetable s={s} />}</div>
    </div>
  )
}

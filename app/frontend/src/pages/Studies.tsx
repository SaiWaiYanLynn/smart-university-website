import { useQuery } from '@tanstack/react-query'
import clsx from 'clsx'
import { useSearchParams } from 'react-router-dom'
import { Card, EmptyState, ErrorState, FilterChips, LoadingBlock, PageHeader, ResponsiveTable, StatCard, StatusPill } from '../components/ui'
import { api } from '../lib/api'
import type { Studies as StudiesData } from '../lib/types'

const DAYS = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday']
type Tab = 'timetable' | 'grades'

function Attendance({ s }: { s: StudiesData }) {
  if (s.attendance.length === 0) return null
  return (
    <Card className="p-4 sm:p-6">
      <h2 className="text-heading-20 text-foreground">Attendance</h2>
      <p className="mt-1 text-body-14 text-muted-foreground">You must attend at least 80 percent of the classes of a course, or you cannot take the final exam (Handbook 2.1).</p>
      <ul className="mt-4 space-y-3">
        {s.attendance.map((a) => (
          <li key={a.code} className="flex flex-wrap items-center gap-x-4 gap-y-1">
            <span className="min-w-0 flex-1 text-body-14 text-foreground">{a.code} {a.title}</span>
            <span className="text-body-14 text-muted-foreground">{a.present} of {a.held} classes, {a.percent} percent</span>
            <StatusPill tone={a.status === 'below' ? 'destructive' : a.status === 'limit' ? 'warning' : 'success'}>{a.status_text}</StatusPill>
          </li>
        ))}
      </ul>
    </Card>
  )
}

function Timetable({ s }: { s: StudiesData }) {
  if (s.timetable.length === 0) return <EmptyState title="No class in your timetable">Your classes show here after registration.</EmptyState>
  return (
    <div className="space-y-6">
    <Attendance s={s} />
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
    </div>
  )
}

/** Average of each semester as bars. The dashed line marks the average of 2.00 that a student needs to graduate. */
function Trend({ semesters }: { semesters: StudiesData['semesters'] }) {
  const list = [...semesters].reverse()
  if (list.length < 2) return null
  const summary = list.map((x) => `${x.name} ${x.gpa.toFixed(2)}`).join(', ')
  return (
    <Card className="p-6">
      <h2 className="text-heading-20 text-foreground">Average by semester</h2>
      <p className="mt-1 text-body-14 text-muted-foreground">The dashed line is the average of 2.00 that you need to graduate.</p>
      <div role="img" aria-label={`Average by semester: ${summary}`} className="relative mt-8 flex h-40 gap-3 border-b border-border sm:gap-6">
        <span aria-hidden className="absolute inset-x-0 border-t border-dashed border-border-strong" style={{ bottom: '50%' }} />
        {list.map((x) => {
          const pct = (x.gpa / 4) * 100
          return (
            <div key={x.name} className="relative h-full flex-1">
              <span aria-hidden className="absolute left-0 right-0 text-center text-label-12 text-foreground" style={{ bottom: `calc(${pct}% + 4px)` }}>{x.gpa.toFixed(2)}</span>
              <span aria-hidden className="absolute bottom-0 left-1/2 w-full max-w-16 -translate-x-1/2 rounded-t-md bg-primary" style={{ height: `${pct}%` }} />
            </div>
          )
        })}
      </div>
      <div aria-hidden className="mt-2 flex gap-3 sm:gap-6">{list.map((x) => <span key={x.name} className="flex-1 text-center text-body-12 text-muted-foreground">{x.name.replace('Semester ', '')}</span>)}</div>
    </Card>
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
      <Trend semesters={s.semesters} />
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

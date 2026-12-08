import clsx from 'clsx'
import { Check } from 'lucide-react'
import type { ReactNode } from 'react'
import { stamp } from '../lib/format'
import type { RequestDetail } from '../lib/types'
import { Card } from './ui'

/* The details, the activity and the four steps of one request. The student page and the staff page share it. */
export function RequestView({ r, who, extra, aside }: { r: RequestDetail; who: string; extra?: [string, string][]; aside?: ReactNode }) {
  const activity: Record<string, string> = {
    submitted: `${who} submitted the request.`, under_review: 'The Registrar started to review the request.',
    ready: 'The document is ready at the Registrar.', collected: 'The document was collected.',
  }
  const current = r.steps.findIndex((s) => s.status === r.status)
  const rows: [string, string][] = [...(extra ?? []), ['Reference', r.id], ['Type', r.type.split(',')[0]], ['Copies', String(r.copies)], ['Delivery', r.delivery], ['Fee', r.fee], ['Submitted', stamp(r.submitted_at)], ['Channel', r.channel]]
  return (
    <div className="mt-6 grid gap-6 lg:grid-cols-[2fr_1fr]">
      <div className="space-y-6">
        <Card className="p-6">
          <h2 className="text-heading-20 text-foreground">Request details</h2>
          <dl className="mt-4 grid grid-cols-[120px_1fr] gap-y-3 text-body-14">
            {rows.map(([k, v]) => (<div key={k} className="contents"><dt className="text-muted-foreground">{k}</dt><dd className="text-label-14 text-foreground">{v}</dd></div>))}
          </dl>
        </Card>
        <Card className="p-6">
          <h2 className="text-heading-20 text-foreground">Activity</h2>
          <ul className="mt-4 space-y-3 text-body-14">
            {r.steps.filter((s) => s.at).reverse().map((s) => (<li key={s.status}><p className="text-body-12 text-muted-foreground">{stamp(s.at!)}</p><p className="text-foreground">{activity[s.status]}</p></li>))}
          </ul>
        </Card>
      </div>
      <div className="space-y-4">
        <Card className="h-fit p-6">
          <h2 className="text-heading-20 text-foreground">Progress</h2>
          <ol className="mt-4 space-y-4">
            {r.steps.map((s, i) => {
              const done = i < current || r.status === 'collected'
              const now = i === current && !done
              return (
                <li key={s.status} aria-current={now ? 'step' : undefined} className="flex gap-3">
                  <span aria-hidden className={clsx('mt-0.5 grid size-5 shrink-0 place-items-center rounded-full border-2', done ? 'border-success bg-success text-success-foreground' : now ? 'border-primary' : 'border-border-strong')}>
                    {done ? <Check className="size-3" /> : now ? <span className="size-2 rounded-full bg-primary" /> : null}
                  </span>
                  <div>
                    <p className="text-label-14 text-foreground">{s.label}<span className="sr-only">{done ? ', done' : now ? ', current step' : ', not reached'}</span></p>
                    <p className="text-body-12 text-muted-foreground">{s.at ? stamp(s.at) : 'Waiting'}</p>
                  </div>
                </li>
              )
            })}
          </ol>
        </Card>
        {aside}
      </div>
    </div>
  )
}

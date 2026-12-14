import { ChevronDown } from 'lucide-react'
import { Link } from 'react-router-dom'
import { Card } from '../components/ui'
import { PublicShell, wrap } from '../components/Public'
import { buttonClass } from '../components/ui'
import { ADMISSION_STEPS, FAQ, REQUIREMENTS, ROUNDS } from '../content/site'

export default function Admissions() {
  return (
    <PublicShell>
      <div className={`${wrap} py-10`}>
        <h1 className="text-heading-40 text-foreground">Admissions</h1>
        <p className="mt-3 max-w-[70ch] text-body-16 text-muted-foreground">Apply for a bachelor or master program for the 2027 intake. All data on this page is sample data.</p>
        <div className="mt-6 flex flex-wrap gap-3">
          <Link to="/programs" className={buttonClass('primary')}>Browse programs</Link>
          <Link to="/contact" className={buttonClass('outline')}>Contact Admissions</Link>
        </div>

        <h2 className="mt-12 text-heading-24 text-foreground">How to apply</h2>
        <ol className="mt-4 grid gap-4 md:grid-cols-2 lg:grid-cols-4">
          {ADMISSION_STEPS.map(([title, text], i) => (
            <li key={title} className="card-enter rounded-lg border border-border bg-surface p-5">
              <span aria-hidden className="grid size-8 place-items-center rounded-full bg-primary text-label-14 text-primary-foreground">{i + 1}</span>
              <h3 className="mt-3 text-label-16 text-foreground">{title}</h3>
              <p className="mt-2 text-body-14 text-muted-foreground">{text}</p>
            </li>
          ))}
        </ol>

        <h2 className="mt-12 text-heading-24 text-foreground">Application rounds</h2>
        <div className="mt-4 overflow-x-auto rounded-lg border border-border bg-surface">
          <table className="w-full min-w-[480px] border-collapse text-left text-body-14">
            <thead className="bg-surface-muted text-overline-12 text-muted-foreground"><tr><th className="px-4 py-3">Round</th><th className="px-4 py-3">Open</th><th className="px-4 py-3">Result</th></tr></thead>
            <tbody>{ROUNDS.map(([r, open, result]) => <tr key={r} className="border-t border-border"><th scope="row" className="px-4 py-3 text-label-14 text-foreground">{r}</th><td className="px-4 py-3 text-foreground">{open}</td><td className="px-4 py-3 text-muted-foreground">{result}</td></tr>)}</tbody>
          </table>
        </div>
        <p className="mt-3 text-body-14 text-muted-foreground">See every date of the year in the <Link to="/calendar" className="text-primary underline">academic calendar</Link>.</p>

        <h2 className="mt-12 text-heading-24 text-foreground">What you need</h2>
        <div className="mt-4 grid gap-4 lg:grid-cols-3">
          {REQUIREMENTS.map((r) => (
            <Card key={r.level} className="p-5">
              <h3 className="text-label-16 text-foreground">{r.level}</h3>
              <ul className="mt-3 list-disc space-y-2 pl-5 text-body-14 text-foreground">{r.items.map((i) => <li key={i}>{i}</li>)}</ul>
            </Card>
          ))}
        </div>

        <h2 className="mt-12 text-heading-24 text-foreground">Questions that applicants ask</h2>
        <div className="mt-4 divide-y divide-border rounded-lg border border-border bg-surface">
          {FAQ.map(([q, a]) => (
            <details key={q} className="group px-5 py-4">
              <summary className="flex cursor-pointer list-none items-center justify-between gap-4 text-label-14 text-foreground marker:content-none">{q}<ChevronDown aria-hidden className="size-4 shrink-0 text-muted-foreground transition-transform group-open:rotate-180" /></summary>
              <p className="mt-2 text-body-14 text-muted-foreground">{a}</p>
            </details>
          ))}
        </div>
      </div>
    </PublicShell>
  )
}

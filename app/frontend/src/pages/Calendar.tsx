import { PublicShell, wrap } from '../components/Public'
import { CALENDAR } from '../content/site'

export default function Calendar() {
  return (
    <PublicShell>
      <div className={`${wrap} py-10`}>
        <h1 className="text-heading-40 text-foreground">Academic calendar</h1>
        <p className="mt-3 max-w-[70ch] text-body-16 text-muted-foreground">The dates of the current year, from the payment deadline to the final exams. All data on this page is sample data.</p>
        {CALENDAR.map((t) => (
          <section key={t.term} className="mt-10">
            <h2 className="text-heading-24 text-foreground">{t.term}</h2>
            <ul className="mt-4 divide-y divide-border rounded-lg border border-border bg-surface">
              {t.events.map(([date, what]) => (
                <li key={date + what} className="grid gap-1 px-5 py-4 sm:grid-cols-[280px_1fr] sm:gap-6">
                  <p className="text-label-14 text-primary">{date}</p>
                  <p className="text-body-14 text-foreground">{what}</p>
                </li>
              ))}
            </ul>
          </section>
        ))}
      </div>
    </PublicShell>
  )
}

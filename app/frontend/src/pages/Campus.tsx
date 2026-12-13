import { Card } from '../components/ui'
import { Photo, PublicShell, wrap } from '../components/Public'
import { CAMPUS, FACTS } from '../content/site'

export default function Campus() {
  return (
    <PublicShell>
      <div className={`${wrap} py-10`}>
        <h1 className="text-heading-40 text-foreground">Campus</h1>
        <p className="mt-3 max-w-[70ch] text-body-16 text-muted-foreground">One green campus with everything a student needs between classes. All data on this page is sample data.</p>
        <dl className="mt-8 grid grid-cols-2 gap-6 rounded-lg border border-border bg-surface p-6 md:grid-cols-3">
          {FACTS.map(([k, v]) => <div key={k}><dt className="text-body-12 text-muted-foreground">{k}</dt><dd className="mt-1 text-label-16 text-foreground">{v}</dd></div>)}
        </dl>
        <div className="mt-10 grid gap-4 md:grid-cols-2 lg:grid-cols-3">
          {CAMPUS.map((c) => (
            <Card key={c.slug} className="overflow-hidden">
              <Photo name={c.photo} alt={c.alt} />
              <div className="p-5"><h2 className="text-label-16 text-foreground">{c.title}</h2><p className="mt-2 text-body-14 text-muted-foreground">{c.text}</p></div>
            </Card>
          ))}
        </div>
      </div>
    </PublicShell>
  )
}

import { Card } from '../components/ui'
import { Photo, PublicShell, wrap } from '../components/Public'
import { FACULTIES } from '../content/site'

export default function Programs() {
  return (
    <PublicShell>
      <div className={`${wrap} py-10`}>
        <h1 className="text-heading-40 text-foreground">Programs</h1>
        <p className="mt-3 max-w-[70ch] text-body-16 text-muted-foreground">Nine programs in four faculties, from bachelor to MBA. Fees are per semester. All data on this page is sample data.</p>
        <nav aria-label="Faculties" className="mt-6 flex flex-wrap gap-2">
          {FACULTIES.map((f) => <a key={f.slug} href={`#${f.slug}`} className="rounded-full border border-border-strong px-3 py-1 text-label-14 text-foreground hover:bg-surface-muted">{f.name.replace('Faculty of ', '')}</a>)}
        </nav>
        {FACULTIES.map((f) => (
          <section key={f.slug} id={f.slug} aria-labelledby={`h-${f.slug}`} className="mt-12 scroll-mt-32">
            <Card className="overflow-hidden md:grid md:grid-cols-[2fr_3fr]">
              <Photo name={f.photo} alt={f.alt} className="h-full md:aspect-auto md:min-h-[240px]" />
              <div className="p-6">
                <h2 id={`h-${f.slug}`} className="text-heading-24 text-foreground">{f.name}</h2>
                <p className="mt-1 text-body-12 text-muted-foreground">Dean: {f.dean}</p>
                <p className="mt-3 text-body-14 text-foreground">{f.about}</p>
              </div>
            </Card>
            <div className="mt-4 grid gap-4 md:grid-cols-2">
              {f.programs.map((p) => (
                <Card key={p.slug} className="p-6">
                  <h3 className="text-label-16 text-foreground">{p.title}</h3>
                  <p className="mt-1 text-body-12 text-muted-foreground">{p.level}, {p.years} years, {p.credits} credits</p>
                  <p className="mt-3 text-body-14 text-foreground">{p.about}</p>
                  <dl className="mt-4 grid grid-cols-[auto_1fr] gap-x-4 gap-y-1 text-body-12">
                    <dt className="text-muted-foreground">Tuition</dt><dd className="text-foreground">{p.tuition.toLocaleString('en-US')} THB per semester</dd>
                    <dt className="text-muted-foreground">Entry</dt><dd className="text-foreground">{p.entry}</dd>
                    <dt className="text-muted-foreground">Key courses</dt><dd className="text-foreground">{p.courses.join(', ')}</dd>
                  </dl>
                </Card>
              ))}
            </div>
          </section>
        ))}
      </div>
    </PublicShell>
  )
}

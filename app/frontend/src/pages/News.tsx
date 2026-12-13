import { Link, useParams } from 'react-router-dom'
import { BackLink, Card, buttonClass } from '../components/ui'
import { Photo, PublicShell, wrap } from '../components/Public'
import { NEWS } from '../content/site'

export function NewsList() {
  return (
    <PublicShell>
      <div className={`${wrap} py-10`}>
        <h1 className="text-heading-40 text-foreground">News</h1>
        <p className="mt-3 text-body-16 text-muted-foreground">Notices for students and visitors. All items are sample data.</p>
        <div className="mt-8 grid gap-4 md:grid-cols-2 lg:grid-cols-3">
          {NEWS.map((n) => (
            <Card key={n.slug} className="relative flex flex-col overflow-hidden hover:border-primary">
              <Photo name={n.photo} alt={n.alt} />
              <div className="flex flex-1 flex-col p-5">
                <p className="text-body-12 text-muted-foreground">{n.category}, {n.date}</p>
                <h2 className="mt-1 text-label-16 text-foreground"><Link to={`/news/${n.slug}`} className="after:absolute after:inset-0 hover:underline">{n.title}</Link></h2>
                <p className="mt-2 text-body-14 text-muted-foreground">{n.summary}</p>
              </div>
            </Card>
          ))}
        </div>
      </div>
    </PublicShell>
  )
}

export function NewsArticle() {
  const { slug } = useParams()
  const i = NEWS.findIndex((n) => n.slug === slug)
  const n = NEWS[i]
  if (!n) return (
    <PublicShell><div className={`${wrap} py-16`}><h1 className="text-heading-32 text-foreground">We could not find this news item</h1>
      <Link to="/news" className={`${buttonClass('primary')} mt-6`}>All news</Link></div></PublicShell>
  )
  const more = NEWS.filter((_, k) => k !== i).slice(0, 2)
  return (
    <PublicShell>
      <article className="mx-auto max-w-[760px] px-4 py-10 md:px-6">
        <BackLink to="/news">All news</BackLink>
        <p className="mt-6 text-body-12 text-muted-foreground">{n.category}, {n.date}</p>
        <h1 className="mt-1 text-heading-32 text-foreground md:text-heading-40">{n.title}</h1>
        <Photo name={n.photo} alt={n.alt} className="mt-6 rounded-lg border border-border" priority />
        <div className="mt-6 space-y-4 text-body-16 text-foreground">{n.body.map((p) => <p key={p}>{p}</p>)}</div>
        <h2 className="mt-12 text-label-16 text-foreground">More news</h2>
        <ul className="mt-3 space-y-2">{more.map((m) => <li key={m.slug}><Link to={`/news/${m.slug}`} className="text-body-14 text-primary underline">{m.title}</Link></li>)}</ul>
      </article>
    </PublicShell>
  )
}

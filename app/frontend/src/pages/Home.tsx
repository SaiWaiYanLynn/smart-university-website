import { CalendarCheck, ClipboardList, MessageCircle } from 'lucide-react'
import { Link } from 'react-router-dom'
import { Photo, PublicShell, wrap } from '../components/Public'
import { buttonClass, Card, DemoLabel } from '../components/ui'
import { CAMPUS, FACULTIES, NEWS, PROGRAMS, VOICES } from '../content/site'

const STATS = [[String(PROGRAMS.length), 'Programs, from bachelor to MBA'], [String(FACULTIES.length), 'Faculties on one campus'], ['9,800', 'Students from 31 countries'], ['420', 'Academic and support staff']]
const SERVICES = [
  { icon: MessageCircle, title: 'Ask the assistant', text: 'Ask about rules, fees and bookings. A rule answer names its handbook section.' },
  { icon: CalendarCheck, title: 'Book a study room', text: 'Reserve a room in one conversation. Nothing is booked before you say yes.' },
  { icon: ClipboardList, title: 'Request documents', text: 'Ask for a transcript or certificate in chat and follow every step.' },
]
const DATES = [['18 December', 'Tuition payment deadline'], ['21 December', 'Semester 1 final exams begin'], ['8 January', 'Scholarship applications close'], ['11 January', 'Semester 2 starts'], ['16 January', 'Open Day for applicants']]
const FEATURED = ['bsc-ict', 'msc-data-science', 'beng-software'].map((s) => PROGRAMS.find((p) => p.slug === s)!)

export default function Home() {
  return (
    <PublicShell>
      <div className={`${wrap} grid items-center gap-10 py-12 lg:grid-cols-2 lg:py-20`}>
        <div>
          <DemoLabel />
          <h1 className="mt-4 text-heading-32 text-foreground md:text-heading-40">One place for everything you need at Thales University</h1>
          <p className="mt-4 text-body-16 text-muted-foreground">Ask a question, book a study room and follow your requests. Every change asks for your yes first.</p>
          <div className="mt-6 flex flex-wrap gap-3">
            <Link to="/login" className={buttonClass('primary')}>Log in to your portal</Link>
            <Link to="/programs" className={buttonClass('outline')}>Browse programs</Link>
          </div>
        </div>
        <Photo name="campus-entrance-hero" alt="The Thales University entrance and tree-lined courtyard" priority className="rounded-lg border border-border shadow-sm" />
      </div>
      <div className="border-y border-border bg-surface">
        <dl className={`${wrap} grid grid-cols-2 gap-6 py-10 md:grid-cols-4`}>
          {STATS.map(([n, label]) => (<div key={label} className="flex flex-col-reverse"><dt className="text-body-14 text-muted-foreground">{label}</dt><dd className="text-heading-40 text-primary">{n}</dd></div>))}
        </dl>
      </div>
      <section className={`${wrap} py-12`} aria-labelledby="services">
        <h2 id="services" className="text-heading-32 text-foreground">What you can do</h2>
        <div className="mt-6 grid gap-4 md:grid-cols-3">
          {SERVICES.map(({ icon: Icon, title, text }) => (
            <Card key={title} className="p-6"><span className="grid size-10 place-items-center rounded-md bg-primary-subtle text-primary-subtle-foreground"><Icon aria-hidden className="size-5" /></span>
              <h3 className="mt-4 text-label-16 text-foreground">{title}</h3><p className="mt-2 text-body-14 text-muted-foreground">{text}</p></Card>
          ))}
        </div>
        <Card className="mt-6 grid gap-4 p-4 sm:p-6 lg:grid-cols-[minmax(0,1fr)_minmax(0,2fr)] lg:items-center lg:gap-8">
          <div>
            <h3 className="text-label-16 text-foreground">Example chat</h3>
            <p className="mt-1 text-body-14 text-muted-foreground">Ask the assistant to find a study room for your group.</p>
          </div>
          <div className="min-w-0 space-y-3">
            <p className="ml-auto w-fit max-w-[85%] rounded-lg bg-primary px-4 py-3 text-body-14 text-primary-foreground">I need a study room for 4 people on Thursday afternoon.</p>
            <p className="w-fit max-w-[85%] rounded-lg border border-border px-4 py-3 text-body-14 text-foreground">Library Room B2 is free from 13:00 to 15:00. Reply with the name of the room.</p>
          </div>
        </Card>
      </section>
      <section className="border-y border-border bg-surface-muted" aria-labelledby="campus-title">
        <div className={`${wrap} py-12`}>
          <div className="flex flex-wrap items-end justify-between gap-3">
            <h2 id="campus-title" className="text-heading-32 text-foreground">Explore the campus</h2>
            <Link to="/campus" className="text-label-14 text-primary underline">See the whole campus</Link>
          </div>
          <div className="mt-6 grid gap-4 md:grid-cols-3">
            {CAMPUS.slice(0, 3).map(({ photo, title, alt, text }) => (
              <Card key={photo} className="overflow-hidden">
                <Photo name={photo} alt={alt} />
                <div className="p-5"><h3 className="text-label-16 text-foreground">{title}</h3><p className="mt-2 text-body-14 text-muted-foreground">{text}</p></div>
              </Card>
            ))}
          </div>
        </div>
      </section>
      <section id="programs" className={`${wrap} scroll-mt-20 py-12`} aria-labelledby="programs-title">
        <div className="flex flex-wrap items-end justify-between gap-3">
          <h2 id="programs-title" className="text-heading-32 text-foreground">Featured programs</h2>
          <Link to="/programs" className="text-label-14 text-primary underline">All {PROGRAMS.length} programs</Link>
        </div>
        <div className="mt-6 grid gap-4 md:grid-cols-3">
          {FEATURED.map((p) => (
            <Card key={p.slug} className="p-6"><h3 className="text-label-16 text-foreground">{p.title}</h3><p className="mt-1 text-body-12 text-muted-foreground">{p.level}, {p.years} years</p><p className="mt-3 text-body-14 text-foreground">{p.about}</p></Card>
          ))}
        </div>
      </section>
      <section aria-labelledby="voices" className={`${wrap} py-12`}>
        <h2 id="voices" className="text-heading-24 text-foreground">What students say</h2>
        <p className="mt-1 text-body-14 text-muted-foreground">Sample quotes for this demonstration.</p>
        <div className="mt-4 grid gap-4 md:grid-cols-3">
          {VOICES.map((v) => (
            <Card key={v.name} className="p-6">
              <p className="text-body-14 text-foreground">&ldquo;{v.quote}&rdquo;</p>
              <p className="mt-4 text-label-14 text-foreground">{v.name}</p>
              <p className="text-body-12 text-muted-foreground">{v.study}</p>
            </Card>
          ))}
        </div>
      </section>
      <div className={`${wrap} grid gap-10 py-12 lg:grid-cols-[2fr_1fr]`}>
        <section aria-labelledby="news">
          <div className="flex flex-wrap items-end justify-between gap-3">
            <h2 id="news" className="text-heading-24 text-foreground">Latest news</h2>
            <Link to="/news" className="text-label-14 text-primary underline">All news</Link>
          </div>
          <div className="mt-4 space-y-3">
            {NEWS.slice(0, 3).map((n) => (
              <Card key={n.slug} className="relative p-4 hover:border-primary"><p className="text-body-12 text-muted-foreground">{n.category}, {n.date}</p>
                <h3 className="mt-1 text-label-16 text-foreground"><Link to={`/news/${n.slug}`} className="after:absolute after:inset-0 hover:underline">{n.title}</Link></h3>
                <p className="mt-1 text-body-14 text-muted-foreground">{n.summary}</p></Card>
            ))}
          </div>
        </section>
        <section aria-labelledby="dates">
          <h2 id="dates" className="text-heading-24 text-foreground">Upcoming dates</h2>
          <ul className="mt-4 space-y-3">
            {DATES.map(([date, what]) => (<li key={date} className="card-enter rounded-lg border border-border bg-surface p-4"><p className="text-label-14 text-primary">{date}</p><p className="text-body-14 text-foreground">{what}</p></li>))}
          </ul>
          <p className="mt-4 text-body-14"><Link to="/calendar" className="text-primary underline">See the full academic calendar</Link></p>
        </section>
      </div>
    </PublicShell>
  )
}

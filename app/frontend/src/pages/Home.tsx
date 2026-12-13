import { CalendarCheck, ClipboardList, MessageCircle } from 'lucide-react'
import { Link } from 'react-router-dom'
import { Logo, ThemeButton } from '../components/AppShell'
import { buttonClass, Card, DemoLabel } from '../components/ui'

const STATS = [['9', 'Programs, from bachelor to MBA'], ['4', 'Faculties on one campus'], ['9,800', 'Students from 31 countries'], ['420', 'Academic and support staff']]
const SERVICES = [
  { icon: MessageCircle, title: 'Ask the assistant', text: 'Ask about rules, fees and bookings. A rule answer names its handbook section.' },
  { icon: CalendarCheck, title: 'Book a study room', text: 'Reserve a room in one conversation. Nothing is booked before you say yes.' },
  { icon: ClipboardList, title: 'Request documents', text: 'Ask for a transcript or certificate in chat and follow every step.' },
]
const CAMPUS = [
  { image: 'campus-library', title: 'University library', alt: 'Students reading at tables beside tall bookshelves',
    text: 'Find course readings, research materials, and a quiet place to study.' },
  { image: 'campus-study-spaces', title: 'Learning Commons', alt: 'Three students working together at a study table',
    text: 'Meet your group, work on a project, or reserve a study room.' },
  { image: 'campus-student-life', title: 'Campus life', alt: 'Students talking in a shaded campus courtyard',
    text: 'Meet classmates and spend time together between classes.' },
]

const PROGRAMS = [
  ['BSc Information and Communication Technology', 'Undergraduate, 4 years', 'Software, networks and data systems.'],
  ['MSc Data Science', 'Postgraduate, 2 years', 'Machine learning and statistics.'],
  ['BEng Software Engineering', 'Undergraduate, 4 years', 'Design, build and test large software systems.'],
]
const NEWS = [
  ['Academic, 7 December 2026', 'Final exams begin on 21 December', 'Check your timetable, and pay any outstanding balance first.'],
  ['Campus, 4 December 2026', 'Library extended hours', 'The Library stays open until 22:00 from 14 December to the end of the exam period.'],
  ['Library, 1 December 2026', 'Study rooms in Learning Commons', 'Rooms C1 and C2 are bookable through the assistant.'],
]
const DATES = [['18 December', 'Tuition payment deadline'], ['21 December', 'Semester 1 final exams begin'], ['11 January', 'Semester 2 starts']]

const wrap = 'mx-auto max-w-[1120px] px-4 md:px-6'

export default function Home() {
  return (
    <div className="min-h-screen bg-background">
      <header className="sticky top-0 z-40 border-b border-border bg-surface">
        <div className="mx-auto flex h-16 max-w-[1440px] items-center justify-between gap-2 px-4 md:px-6">
          <Logo />
          <div className="flex items-center gap-2"><Link to="/handbook" className={`${buttonClass('ghost')} max-sm:hidden`}>Handbook</Link><ThemeButton /><Link to="/login" className={buttonClass('primary')}>Log in</Link></div>
        </div>
      </header>
      <main>
        <div className={`${wrap} grid items-center gap-10 py-12 lg:grid-cols-2 lg:py-20`}>
          <div>
            <DemoLabel />
            <h1 className="mt-4 text-heading-32 text-foreground md:text-heading-40">One place for everything you need at Thales University</h1>
            <p className="mt-4 text-body-16 text-muted-foreground">Ask a question, book a study room and follow your requests. Every change asks for your yes first.</p>
            <div className="mt-6 flex flex-wrap gap-3">
              <Link to="/login" className={buttonClass('primary')}>Log in to your portal</Link>
              <a href="#programs" className={buttonClass('outline')}>Browse programs</a>
            </div>
          </div>
          <img
            src="/campus-entrance-hero.webp"
            alt="The Thales University entrance and tree-lined courtyard"
            width={1200}
            height={800}
            fetchPriority="high"
            className="aspect-[3/2] w-full rounded-lg border border-border object-cover shadow-sm"
          />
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
            <h2 id="campus-title" className="text-heading-32 text-foreground">Explore the campus</h2>
            <div className="mt-6 grid gap-4 md:grid-cols-3">
              {CAMPUS.map(({ image, title, alt, text }) => (
                <Card key={image} className="overflow-hidden">
                  <img src={`/${image}.webp`} alt={alt} width={720} height={480} loading="lazy" decoding="async"
                    className="aspect-[3/2] w-full object-cover" />
                  <div className="p-5">
                    <h3 className="text-label-16 text-foreground">{title}</h3>
                    <p className="mt-2 text-body-14 text-muted-foreground">{text}</p>
                  </div>
                </Card>
              ))}
            </div>
          </div>
        </section>
        <section id="programs" className={`${wrap} scroll-mt-20 py-12`} aria-labelledby="programs-title">
          <h2 id="programs-title" className="text-heading-32 text-foreground">Featured programs</h2>
          <div className="mt-6 grid gap-4 md:grid-cols-3">
            {PROGRAMS.map(([title, level, text]) => (
              <Card key={title} className="p-6"><h3 className="text-label-16 text-foreground">{title}</h3><p className="mt-1 text-body-12 text-muted-foreground">{level}</p><p className="mt-3 text-body-14 text-muted-foreground">{text}</p></Card>
            ))}
          </div>
        </section>
        <div className={`${wrap} grid gap-10 py-12 lg:grid-cols-[2fr_1fr]`}>
          <section aria-labelledby="news">
            <h2 id="news" className="text-heading-24 text-foreground">Latest news</h2>
            <div className="mt-4 space-y-3">
              {NEWS.map(([meta, title, text]) => (<Card key={title} className="p-4"><p className="text-body-12 text-muted-foreground">{meta}</p><h3 className="mt-1 text-label-16 text-foreground">{title}</h3><p className="mt-1 text-body-14 text-muted-foreground">{text}</p></Card>))}
            </div>
          </section>
          <section aria-labelledby="dates">
            <h2 id="dates" className="text-heading-24 text-foreground">Upcoming dates</h2>
            <ul className="mt-4 space-y-3">
              {DATES.map(([date, what]) => (<li key={date} className="card-enter rounded-lg border border-border bg-surface p-4"><p className="text-label-14 text-primary">{date}</p><p className="text-body-14 text-foreground">{what}</p></li>))}
            </ul>
          </section>
        </div>
      </main>
      <footer className="border-t border-border bg-surface">
        <p className={`${wrap} py-6 text-body-12 text-muted-foreground`}>Thales University is fictional. This is a student prototype with sample data. <Link to="/handbook" className="text-primary underline">Student Handbook</Link></p>
      </footer>
    </div>
  )
}

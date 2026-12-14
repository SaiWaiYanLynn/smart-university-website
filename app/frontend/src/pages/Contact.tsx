import { Mail, MapPin, Phone } from 'lucide-react'
import { Card } from '../components/ui'
import { PublicShell, wrap } from '../components/Public'
import { OFFICES } from '../content/site'

export default function Contact() {
  return (
    <PublicShell>
      <div className={`${wrap} py-10`}>
        <h1 className="text-heading-40 text-foreground">Contact</h1>
        <p className="mt-3 max-w-[70ch] text-body-16 text-muted-foreground">Find the office that can help you. A student who is signed in can also ask the assistant. All data on this page is sample data.</p>
        <div className="mt-8 grid gap-4 md:grid-cols-2 lg:grid-cols-3">
          {OFFICES.map((o) => (
            <Card key={o.name} className="p-5">
              <h2 className="text-label-16 text-foreground">{o.name}</h2>
              <p className="mt-2 text-body-14 text-muted-foreground">{o.about}</p>
              <dl className="mt-4 space-y-2 text-body-14 text-foreground">
                <div className="flex gap-2"><dt className="sr-only">Place</dt><MapPin aria-hidden className="mt-0.5 size-4 shrink-0 text-muted-foreground" /><dd>{o.where}. {o.hours}.</dd></div>
                <div className="flex gap-2"><dt className="sr-only">Email</dt><Mail aria-hidden className="mt-0.5 size-4 shrink-0 text-muted-foreground" /><dd><a href={`mailto:${o.email}`} className="text-primary underline">{o.email}</a></dd></div>
                <div className="flex gap-2"><dt className="sr-only">Phone</dt><Phone aria-hidden className="mt-0.5 size-4 shrink-0 text-muted-foreground" /><dd>{o.phone}</dd></div>
              </dl>
            </Card>
          ))}
        </div>
        <section className="mt-10 grid gap-4 md:grid-cols-2">
          <Card className="p-6">
            <h2 className="text-heading-20 text-foreground">Visit the campus</h2>
            <p className="mt-2 text-body-14 text-muted-foreground">Thales University, 1 University Road, Bangkok 10000. Visitors are welcome on weekdays from 09:00 to 16:00. Ask for a campus tour at the Admissions desk in Building 1.</p>
          </Card>
          <Card className="p-6">
            <h2 className="text-heading-20 text-foreground">Getting here</h2>
            <ul className="mt-2 list-disc space-y-1 pl-5 text-body-14 text-muted-foreground">
              <li>Train: a free shuttle runs from the nearest station every 15 minutes on weekdays.</li>
              <li>Bus: lines 8 and 24 stop at the main gate.</li>
              <li>Car: visitors park in the car park of Building 1. The first two hours are free.</li>
            </ul>
          </Card>
        </section>
      </div>
    </PublicShell>
  )
}

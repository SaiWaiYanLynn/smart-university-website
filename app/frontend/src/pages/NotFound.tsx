import { Link } from 'react-router-dom'
import { buttonClass } from '../components/ui'

export default function NotFound() {
  return (
    <main className="mx-auto max-w-md px-4 py-20 text-center">
      <p className="text-overline-12 text-muted-foreground">Error 404</p>
      <h1 className="mt-2 text-heading-32 text-foreground">This page does not exist</h1>
      <p className="mt-2 text-body-16 text-muted-foreground">The address may be wrong, or the page may have moved.</p>
      <Link to="/" className={`${buttonClass('primary')} mt-6`}>Go to the start</Link>
    </main>
  )
}

import { Eye, EyeOff } from 'lucide-react'
import { useState, type FormEvent } from 'react'
import { Link, Navigate, useNavigate } from 'react-router-dom'
import { Logo, ThemeButton } from '../components/AppShell'
import { Banner, Button, Card, DemoLabel, TextField } from '../components/ui'
import { ApiError } from '../lib/api'
import { useAuth } from '../lib/auth'
import type { User } from '../lib/types'

const DEMO_ACCOUNTS = [
  { name: 'Wai Yan Lynn', note: 'Student, 67111411', username: '67111411' },
  { name: 'John', note: 'Student, 67111422', username: '67111422' },
  { name: 'Siriporn K.', note: 'Student Services staff', username: 'siriporn.k' },
]
const DEMO_PASSWORD = 'thales'

export const homeFor = (u: User) => (u.role === 'staff' ? '/staff/queue' : '/dashboard')

export default function Login() {
  const { user, signIn } = useAuth()
  const navigate = useNavigate()
  const [username, setUsername] = useState('')
  const [password, setPassword] = useState('')
  const [show, setShow] = useState(false)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState<{ message: string; left: number } | null>(null)
  const [missing, setMissing] = useState<{ username?: string; password?: string }>({})

  if (user) return <Navigate to={homeFor(user)} replace />

  async function attempt(u: string, p: string) {
    setBusy(true)
    setError(null)
    try {
      navigate(homeFor(await signIn(u, p)), { replace: true })
    } catch (e) {
      if (e instanceof ApiError && e.detail && typeof e.detail === 'object') {
        const d = e.detail as { message: string; tries_left: number }
        setError({ message: d.message, left: d.tries_left })
      } else {
        setError({ message: e instanceof Error ? e.message : 'Something went wrong. Try again.', left: -1 })
      }
    } finally {
      setBusy(false)
    }
  }

  function submit(ev: FormEvent) {
    ev.preventDefault()
    const m = { username: username.trim() ? undefined : 'Enter your username.', password: password ? undefined : 'Enter your password.' }
    setMissing(m)
    if (m.username || m.password) return
    void attempt(username, password)
  }

  const wrong = error && error.left >= 0
  return (
    <div className="min-h-screen bg-background">
      <header className="border-b border-border bg-surface">
        <div className="mx-auto flex h-16 max-w-[1440px] items-center justify-between px-4 md:px-6"><Link to="/" aria-label="Thales University, public home page"><Logo /></Link><ThemeButton /></div>
      </header>
      <main className="mx-auto flex max-w-[1120px] flex-col items-center px-4 py-10 md:py-14">
        <Logo subtitle="Student Services" />
        <Card className="mt-6 w-full max-w-[420px] p-6">
          <h1 className="text-heading-24 text-foreground">Log in to your portal</h1>
          <p className="mt-1 text-body-14 text-muted-foreground">Use the account that the University gave you.</p>
          <form onSubmit={submit} noValidate className="mt-5 space-y-5">
            {error && (
              <Banner tone="error" title="We could not log you in">
                <p>{error.message}{error.left > 0 ? ` You have ${error.left} ${error.left === 1 ? 'try' : 'tries'} left.` : ''}</p>
              </Banner>
            )}
            <TextField label="Username" value={username} onChange={(e) => setUsername(e.target.value)} autoComplete="username" error={missing.username}
              hint="Students use the eight digit student ID. Staff use the staff handle." />
            <TextField label="Password" type={show ? 'text' : 'password'} value={password} onChange={(e) => setPassword(e.target.value)} autoComplete="current-password"
              error={missing.password ?? (wrong ? 'The password is not correct.' : undefined)}
              trailing={<button type="button" aria-label={show ? 'Hide the password' : 'Show the password'} onClick={() => setShow(!show)} className="grid size-8 place-items-center rounded-md text-foreground hover:bg-surface-muted">{show ? <EyeOff className="size-4" /> : <Eye className="size-4" />}</button>} />
            <Button type="submit" className="w-full" disabled={busy}>{busy ? 'Logging in' : 'Log in'}</Button>
          </form>
        </Card>
        <p className="mt-4 text-body-12 text-muted-foreground">Accounts are created by the University. There is no self-registration.</p>

        <Card className="mt-8 w-full max-w-[420px] p-6">
          <div className="flex items-center justify-between gap-2">
            <h2 className="text-label-16 text-foreground">Demo accounts</h2>
            <DemoLabel />
          </div>
          <p className="mt-1 text-body-14 text-muted-foreground">This is a prototype. Choose an account to sign in. The demo password is <code className="rounded bg-surface-muted px-1">{DEMO_PASSWORD}</code>.</p>
          <ul className="mt-4 space-y-2">
            {DEMO_ACCOUNTS.map((a) => (
              <li key={a.username}>
                <button type="button" disabled={busy} onClick={() => void attempt(a.username, DEMO_PASSWORD)}
                  className="flex w-full items-center justify-between rounded-md border border-border-strong px-3 py-2 text-left hover:bg-surface-muted disabled:opacity-50">
                  <span className="text-label-14 text-foreground">{a.name}</span>
                  <span className="text-body-12 text-muted-foreground">{a.note}</span>
                </button>
              </li>
            ))}
          </ul>
        </Card>
      </main>
    </div>
  )
}

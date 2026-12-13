import clsx from 'clsx'
import { useQuery } from '@tanstack/react-query'
import { Bell, MessageCircle, Menu, Moon, Sun, X } from 'lucide-react'
import { useState } from 'react'
import { Link, NavLink, Outlet, useNavigate } from 'react-router-dom'
import { api } from '../lib/api'
import { useAuth } from '../lib/auth'
import { currentTheme, toggleTheme } from '../lib/theme'
import { buttonClass } from './ui'

export function Logo({ subtitle }: { subtitle?: string }) {
  return (
    <span className="inline-flex items-center gap-2.5">
      <span aria-hidden className="grid size-8 place-items-center rounded-md bg-primary text-label-16 text-primary-foreground">T</span>
      <span className="leading-tight">
        <span className="block whitespace-nowrap text-label-16 text-foreground">Thales University</span>
        {subtitle && <span className="block text-body-12 text-muted-foreground">{subtitle}</span>}
      </span>
    </span>
  )
}

export function ThemeButton() {
  const [theme, setTheme] = useState(currentTheme())
  return (
    <button type="button" aria-label={theme === 'dark' ? 'Switch to the light theme' : 'Switch to the dark theme'} onClick={() => setTheme(toggleTheme())}
      className="grid size-10 place-items-center rounded-md text-foreground hover:bg-surface-muted">
      {theme === 'dark' ? <Sun className="size-5" /> : <Moon className="size-5" />}
    </button>
  )
}

const LINKS = [
  { to: '/dashboard', label: 'Dashboard' },
  { to: '/studies', label: 'Studies' },
  { to: '/library', label: 'Library' },
  { to: '/fees', label: 'Fees' },
  { to: '/requests', label: 'My requests' },
  { to: '/bookings', label: 'My bookings' },
  { to: '/handbook', label: 'Handbook' },
]

const linkClass = ({ isActive }: { isActive: boolean }) =>
  clsx('whitespace-nowrap rounded-md px-2.5 py-2 text-label-14 transition-colors', isActive ? 'bg-primary-subtle text-primary-subtle-foreground' : 'text-foreground hover:bg-surface-muted')

export function StudentShell() {
  const { user, signOut } = useAuth()
  const navigate = useNavigate()
  const [open, setOpen] = useState(false)
  const unread = useQuery({ queryKey: ['notifications'], queryFn: () => api<{ unread: number }>('/notifications'), refetchInterval: 15000 })
  const hasUnread = (unread.data?.unread ?? 0) > 0

  return (
    <div className="min-h-screen bg-background">
      <header className="sticky top-0 z-40 border-b border-border bg-surface">
        <div className="mx-auto flex h-16 max-w-[1440px] items-center gap-4 px-4 md:px-6">
          <Link to="/dashboard"><Logo /></Link>
          <nav aria-label="Main" className="hidden items-center xl:flex">
            {LINKS.map((l) => <NavLink key={l.to} to={l.to} className={linkClass}>{l.label}</NavLink>)}
          </nav>
          <div className="ml-auto flex items-center gap-1 md:gap-2">
            <Link to="/assistant" className={clsx(buttonClass('accent', 'sm'), 'max-sm:hidden')}><MessageCircle className="size-4" aria-hidden />Ask assistant</Link>
            <Link to="/assistant" aria-label="Ask assistant" className="grid size-10 place-items-center rounded-md bg-accent text-accent-foreground sm:hidden"><MessageCircle className="size-5" /></Link>
            <ThemeButton />
            <Link to="/notifications" aria-label={hasUnread ? 'Notifications, you have unread messages' : 'Notifications'} className="relative grid size-10 place-items-center rounded-md text-foreground hover:bg-surface-muted">
              <Bell className="size-5" />
              {hasUnread && <span aria-hidden className="absolute right-2.5 top-2.5 size-2 rounded-full bg-primary" />}
            </Link>
            <Link to="/profile" className="hidden items-center gap-2 rounded-md p-1 hover:bg-surface-muted md:flex">
              <span aria-hidden className="grid size-8 place-items-center rounded-full bg-primary-subtle text-label-12 text-primary-subtle-foreground">{user?.initials}</span>
              <span className="text-label-14 text-foreground xl:sr-only 2xl:not-sr-only">{user?.name}</span>
              <span className="sr-only">, your profile</span>
            </Link>
            <button type="button" className={clsx(buttonClass('ghost', 'sm'), 'max-md:hidden')} onClick={async () => { await signOut(); navigate('/login') }}>Log out</button>
            <button type="button" aria-label={open ? 'Close the menu' : 'Open the menu'} aria-expanded={open} onClick={() => setOpen(!open)} className="grid size-10 place-items-center rounded-md hover:bg-surface-muted xl:hidden">
              {open ? <X className="size-5" /> : <Menu className="size-5" />}
            </button>
          </div>
        </div>
        {open && (
          <nav aria-label="Menu" className="border-t border-border bg-surface px-4 py-3 xl:hidden">
            <div className="flex flex-col gap-1">
              {[...LINKS, { to: '/assistant', label: 'Ask assistant' }, { to: '/notifications', label: 'Notifications' }, { to: '/profile', label: 'Profile' }].map((l) => (
                <NavLink key={l.to} to={l.to} className={linkClass} onClick={() => setOpen(false)}>{l.label}</NavLink>
              ))}
              <button type="button" className="rounded-md px-3 py-2 text-left text-label-14 text-foreground hover:bg-surface-muted" onClick={async () => { await signOut(); navigate('/login') }}>
                Log out ({user?.name})
              </button>
            </div>
          </nav>
        )}
      </header>
      <main className="mx-auto max-w-[1120px] px-4 py-8 md:px-6 md:py-10"><Outlet /></main>
    </div>
  )
}

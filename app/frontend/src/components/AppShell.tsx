import clsx from 'clsx'
import { useQuery } from '@tanstack/react-query'
import { Bell, MessageCircle, Menu, Moon, Sun, X } from 'lucide-react'
import { useRef, useState, type KeyboardEvent } from 'react'
import { Link, NavLink, Outlet, useNavigate } from 'react-router-dom'
import { api } from '../lib/api'
import { useAuth } from '../lib/auth'
import { currentTheme, toggleTheme } from '../lib/theme'
import { AssistantLink } from './AssistantPopup'
import { buttonClass } from './ui'

export function Logo({ subtitle, compactOnSmallScreen = false }: { subtitle?: string; compactOnSmallScreen?: boolean }) {
  return (
    <span className="inline-flex items-center gap-2.5">
      <img src="/favicon.svg" alt="" width={32} height={32} className="size-8 shrink-0" />
      <span className={clsx('leading-tight', compactOnSmallScreen && 'max-[399px]:sr-only')}>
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
  const menuButton = useRef<HTMLButtonElement>(null)

  function closeMenuOnEscape(event: KeyboardEvent) {
    if (event.key === 'Escape' && open) {
      setOpen(false)
      menuButton.current?.focus()
    }
  }
  const unread = useQuery({ queryKey: ['notifications'], queryFn: () => api<{ unread: number }>('/notifications'), refetchInterval: 15000 })
  const hasUnread = (unread.data?.unread ?? 0) > 0

  return (
    <div className="min-h-screen bg-background">
      <a href="#main" className="sr-only z-50 rounded-md bg-surface px-4 py-2 text-label-14 text-foreground shadow-md focus:not-sr-only focus:fixed focus:left-4 focus:top-4">Skip to the main content</a>
      <header onKeyDown={closeMenuOnEscape} className="sticky top-0 z-40 border-b border-border bg-surface">
        <div className="mx-auto flex h-16 max-w-[1440px] items-center gap-4 px-4 md:px-6">
          <Link to="/dashboard" onClick={() => setOpen(false)}><Logo compactOnSmallScreen /></Link>
          <nav aria-label="Main" className="hidden items-center xl:flex">
            {LINKS.map((l) => <NavLink key={l.to} to={l.to} className={linkClass}>{l.label}</NavLink>)}
          </nav>
          <div className="ml-auto flex items-center gap-1 md:gap-2">
            <AssistantLink to="/assistant" aria-label="Ask assistant"
              className={({ isActive }) => clsx(buttonClass('accent', 'sm'), 'max-sm:size-10 max-sm:px-0', isActive && 'ring-2 ring-primary ring-offset-2 ring-offset-surface')}>
              <MessageCircle className="size-4 max-sm:size-5" aria-hidden /><span className="max-sm:hidden">Ask assistant</span>
            </AssistantLink>
            <ThemeButton />
            <NavLink to="/notifications" aria-label={hasUnread ? 'Notifications, you have unread messages' : 'Notifications'} onClick={() => setOpen(false)}
              className={({ isActive }) => clsx('relative grid size-10 place-items-center rounded-md', isActive ? 'bg-primary-subtle text-primary-subtle-foreground' : 'text-foreground hover:bg-surface-muted')}>
              <Bell className="size-5" />
              {hasUnread && <span aria-hidden className="absolute right-2.5 top-2.5 size-2 rounded-full bg-primary" />}
            </NavLink>
            <Link to="/profile" className="hidden items-center gap-2 rounded-md p-1 hover:bg-surface-muted md:flex" onClick={() => setOpen(false)}>
              <span aria-hidden className="grid size-8 place-items-center rounded-full bg-primary-subtle text-label-12 text-primary-subtle-foreground">{user?.initials}</span>
              <span className="text-label-14 text-foreground xl:sr-only 2xl:not-sr-only">{user?.name}</span>
              <span className="sr-only">, your profile</span>
            </Link>
            <button type="button" className={clsx(buttonClass('ghost', 'sm'), 'max-md:hidden')} onClick={async () => { await signOut(); navigate('/login') }}>Log out</button>
            <button ref={menuButton} type="button" aria-controls="student-mobile-menu" aria-label={open ? 'Close the menu' : 'Open the menu'} aria-expanded={open} onClick={() => setOpen(!open)} className="grid size-10 place-items-center rounded-md hover:bg-surface-muted xl:hidden">
              {open ? <X className="size-5" /> : <Menu className="size-5" />}
            </button>
          </div>
        </div>
        <nav id="student-mobile-menu" aria-label="Menu" className={clsx('border-t border-border bg-surface px-4 py-3 xl:hidden', !open && 'hidden')}>
          <div className="flex flex-col gap-1">
            {LINKS.map((l) => (
              <NavLink key={l.to} to={l.to} className={linkClass} onClick={() => setOpen(false)}>{l.label}</NavLink>
            ))}
            <AssistantLink to="/assistant" className={linkClass}>Ask assistant</AssistantLink>
            <NavLink to="/notifications" className={linkClass} onClick={() => setOpen(false)}>Notifications</NavLink>
            <NavLink to="/profile" className={linkClass} onClick={() => setOpen(false)}>Profile</NavLink>
            <button type="button" className="rounded-md px-3 py-2 text-left text-label-14 text-foreground hover:bg-surface-muted" onClick={async () => { await signOut(); navigate('/login') }}>
              Log out ({user?.name})
            </button>
          </div>
        </nav>
      </header>
      <main id="main" tabIndex={-1} className="mx-auto max-w-[1120px] px-4 py-8 outline-none md:px-6 md:py-10"><Outlet /></main>
    </div>
  )
}

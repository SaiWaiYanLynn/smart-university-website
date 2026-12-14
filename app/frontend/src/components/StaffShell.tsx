import clsx from 'clsx'
import { useQuery } from '@tanstack/react-query'
import { Bell, BookOpen, ClipboardList, GraduationCap, Library, LogOut, Menu, MessageCircle, MessagesSquare, ScrollText, UserRound, Users, Wallet, X } from 'lucide-react'
import { useEffect, useRef, useState, type KeyboardEvent } from 'react'
import { Link, NavLink, Outlet, useNavigate } from 'react-router-dom'
import { api } from '../lib/api'
import { useAuth } from '../lib/auth'
import { can } from '../lib/rights'
import type { QueueItem } from '../lib/types'
import { AssistantLink } from './AssistantPopup'
import { Logo, ThemeButton } from './AppShell'

const itemClass = ({ isActive }: { isActive: boolean }) =>
  clsx('flex items-center gap-3 rounded-md px-3 py-2 text-label-14 transition-colors', isActive ? 'bg-primary-subtle text-primary-subtle-foreground' : 'text-foreground hover:bg-surface-muted')

export function StaffShell() {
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
  const isInstructor = user?.role === 'instructor'
  const q = useQuery({ queryKey: ['staff-queue'], queryFn: () => api<{ items: QueueItem[]; waiting_chats: number }>('/staff/queue'), refetchInterval: 5000, enabled: !isInstructor })
  // A chat that starts to wait for staff shows an alert, so nobody has to watch the queue.
  const [alert, setAlert] = useState<QueueItem | null>(null)
  const known = useRef<Set<string> | null>(null)
  useEffect(() => {
    if (!q.data) return
    const waiting = q.data.items.filter((i) => i.kind === 'chat' && i.state === 'Waiting for staff')
    const fresh = known.current ? waiting.find((i) => !known.current!.has(String(i.id))) : undefined
    known.current = new Set(waiting.map((i) => String(i.id)))
    if (fresh) setAlert(fresh)
  }, [q.data])
  const waiting = q.data?.waiting_chats ?? 0
  const total = q.data?.items.length ?? 0
  const nav = (
    <nav aria-label={isInstructor ? 'Instructor console' : 'Staff console'} className="flex flex-col gap-1">
      <p className="px-3 pb-1 text-overline-12 text-muted-foreground">Workspace</p>
      {isInstructor && <>
        <NavLink to="/instructor" end className={itemClass} onClick={() => setOpen(false)}><GraduationCap className="size-4" aria-hidden />My classes</NavLink>
        <NavLink to="/instructor/advisees" className={itemClass} onClick={() => setOpen(false)}><Users className="size-4" aria-hidden />My advisees</NavLink>
        <AssistantLink to="/instructor/assistant" className={itemClass}><MessageCircle className="size-4" aria-hidden />Ask the assistant</AssistantLink>
        <NavLink to="/instructor/profile" className={itemClass} onClick={() => setOpen(false)}><UserRound className="size-4" aria-hidden />Profile</NavLink>
        <NavLink to="/handbook" className={itemClass} onClick={() => setOpen(false)}><BookOpen className="size-4" aria-hidden />Handbook</NavLink>
      </>}
      {!isInstructor && <>
      {(can(user, 'chats') || can(user, 'requests')) && <NavLink to="/staff/queue" className={itemClass} onClick={() => setOpen(false)}><ClipboardList className="size-4" aria-hidden />Queue<Badge n={total} /></NavLink>}
      {can(user, 'chats') && <NavLink to="/staff/conversations" className={itemClass} onClick={() => setOpen(false)}><MessagesSquare className="size-4" aria-hidden />Conversations<Badge n={waiting} /></NavLink>}
      {can(user, 'payments') && <NavLink to="/staff/fees" className={itemClass} onClick={() => setOpen(false)}><Wallet className="size-4" aria-hidden />Unpaid fees</NavLink>}
      {can(user, 'library') && <NavLink to="/staff/loans" className={itemClass} onClick={() => setOpen(false)}><Library className="size-4" aria-hidden />Library loans</NavLink>}
      <AssistantLink to="/staff/assistant" className={itemClass}><MessageCircle className="size-4" aria-hidden />Ask the assistant</AssistantLink>
      <NavLink to="/staff/audit" className={itemClass} onClick={() => setOpen(false)}><ScrollText className="size-4" aria-hidden />Audit log</NavLink>
      <NavLink to="/staff/profile" className={itemClass} onClick={() => setOpen(false)}><UserRound className="size-4" aria-hidden />Profile</NavLink>
      <NavLink to="/handbook" className={itemClass} onClick={() => setOpen(false)}><BookOpen className="size-4" aria-hidden />Handbook</NavLink>
      </>}
    </nav>
  )
  const account = (
    <div className="space-y-3">
      <div className="flex items-center gap-3">
        <span aria-hidden className="grid size-8 shrink-0 place-items-center rounded-full bg-primary-subtle text-label-12 text-primary-subtle-foreground">{user?.initials}</span>
        <div className="min-w-0"><p className="truncate text-label-14 text-foreground">{user?.name}</p><p className="truncate text-body-12 text-muted-foreground">{user?.unit}</p></div>
      </div>
      <button type="button" onClick={async () => { await signOut(); navigate('/login') }} className="inline-flex min-h-10 items-center gap-2 rounded-md px-3 text-label-14 text-foreground hover:bg-surface-muted"><LogOut className="size-4" aria-hidden />Log out</button>
    </div>
  )
  return (
    <div className="min-h-screen bg-background md:grid md:grid-cols-[240px_minmax(0,1fr)] md:grid-rows-[auto_1fr]">
      <a href="#main" className="sr-only z-50 rounded-md bg-surface px-4 py-2 text-label-14 text-foreground shadow-md focus:not-sr-only focus:fixed focus:left-4 focus:top-4">Skip to the main content</a>
      <aside className="hidden border-r border-border bg-surface md:sticky md:top-0 md:row-span-2 md:col-start-1 md:row-start-1 md:flex md:h-screen md:flex-col md:justify-between md:p-4">
        <div className="space-y-6"><Logo subtitle={isInstructor ? 'Instructor console' : 'Staff console'} />{nav}</div>
        {account}
      </aside>
      <header onKeyDown={closeMenuOnEscape} className="flex h-16 items-center justify-between gap-2 border-b border-border bg-surface px-4 md:col-start-2 md:row-start-1 md:justify-end md:px-8">
        <div className="md:hidden"><Logo subtitle={isInstructor ? 'Instructor console' : 'Staff console'} /></div>
        <div className="flex items-center gap-1">
          <button ref={menuButton} type="button" aria-controls="staff-mobile-menu" aria-label={open ? 'Close the menu' : 'Open the menu'} aria-expanded={open} onClick={() => setOpen(!open)} className="grid size-10 place-items-center rounded-md hover:bg-surface-muted md:hidden">{open ? <X className="size-5" /> : <Menu className="size-5" />}</button>
          <ThemeButton />
        </div>
      </header>
      <div id="staff-mobile-menu" onKeyDown={closeMenuOnEscape} className={clsx('space-y-4 border-b border-border bg-surface p-4 md:hidden', !open && 'hidden')}>{open && <>{nav}{account}</>}</div>
      <main id="main" tabIndex={-1} className="min-w-0 px-4 py-6 outline-none md:col-start-2 md:row-start-2 md:px-8 md:py-8">
        {alert && (
          <div role="status" className="mb-6 flex flex-wrap items-center gap-3 rounded-md border border-warning bg-warning-subtle p-4 text-warning-subtle-foreground">
            <Bell aria-hidden className="size-5 shrink-0" />
            <p className="min-w-0 flex-1 text-label-14">New chat waits for staff: {alert.title}</p>
            <Link to={`/staff/conversations/${alert.id}`} onClick={() => setAlert(null)} className="text-label-14 underline underline-offset-2">Open the chat</Link>
            <button type="button" aria-label="Dismiss the alert" onClick={() => setAlert(null)} className="rounded-md p-1 hover:bg-warning/20"><X className="size-4" /></button>
          </div>
        )}
        <Outlet />
      </main>
    </div>
  )
}

function Badge({ n }: { n: number }) {
  if (!n) return null
  return <span className="ml-auto grid min-w-5 place-items-center rounded-full bg-surface-muted px-1.5 text-label-12 text-muted-foreground">{n}</span>
}

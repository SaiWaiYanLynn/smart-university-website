import clsx from 'clsx'
import { useQuery } from '@tanstack/react-query'
import { BookOpen, ClipboardList, LogOut, Menu, MessageCircle, MessagesSquare, ScrollText, UserRound, X } from 'lucide-react'
import { useRef, useState, type KeyboardEvent } from 'react'
import { NavLink, Outlet, useNavigate } from 'react-router-dom'
import { api } from '../lib/api'
import { useAuth } from '../lib/auth'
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
  const q = useQuery({ queryKey: ['staff-queue'], queryFn: () => api<{ items: unknown[]; waiting_chats: number }>('/staff/queue'), refetchInterval: 5000 })
  const waiting = q.data?.waiting_chats ?? 0
  const total = q.data?.items.length ?? 0
  const nav = (
    <nav aria-label="Staff console" className="flex flex-col gap-1">
      <p className="px-3 pb-1 text-overline-12 text-muted-foreground">Workspace</p>
      <NavLink to="/staff/queue" className={itemClass} onClick={() => setOpen(false)}><ClipboardList className="size-4" aria-hidden />Queue<Badge n={total} /></NavLink>
      <NavLink to="/staff/conversations" className={itemClass} onClick={() => setOpen(false)}><MessagesSquare className="size-4" aria-hidden />Conversations<Badge n={waiting} /></NavLink>
      <AssistantLink to="/staff/assistant" className={itemClass}><MessageCircle className="size-4" aria-hidden />Ask the assistant</AssistantLink>
      <NavLink to="/staff/audit" className={itemClass} onClick={() => setOpen(false)}><ScrollText className="size-4" aria-hidden />Audit log</NavLink>
      <NavLink to="/staff/profile" className={itemClass} onClick={() => setOpen(false)}><UserRound className="size-4" aria-hidden />Profile</NavLink>
      <NavLink to="/handbook" className={itemClass} onClick={() => setOpen(false)}><BookOpen className="size-4" aria-hidden />Handbook</NavLink>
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
      <aside className="hidden border-r border-border bg-surface md:sticky md:top-0 md:row-span-2 md:col-start-1 md:row-start-1 md:flex md:h-screen md:flex-col md:justify-between md:p-4">
        <div className="space-y-6"><Logo subtitle="Staff console" />{nav}</div>
        {account}
      </aside>
      <header onKeyDown={closeMenuOnEscape} className="flex h-16 items-center justify-between gap-2 border-b border-border bg-surface px-4 md:col-start-2 md:row-start-1 md:justify-end md:px-8">
        <div className="md:hidden"><Logo subtitle="Staff console" /></div>
        <div className="flex items-center gap-1">
          <button ref={menuButton} type="button" aria-controls="staff-mobile-menu" aria-label={open ? 'Close the menu' : 'Open the menu'} aria-expanded={open} onClick={() => setOpen(!open)} className="grid size-10 place-items-center rounded-md hover:bg-surface-muted md:hidden">{open ? <X className="size-5" /> : <Menu className="size-5" />}</button>
          <ThemeButton />
        </div>
      </header>
      <div id="staff-mobile-menu" onKeyDown={closeMenuOnEscape} className={clsx('space-y-4 border-b border-border bg-surface p-4 md:hidden', !open && 'hidden')}>{open && <>{nav}{account}</>}</div>
      <main className="min-w-0 px-4 py-6 md:col-start-2 md:row-start-2 md:px-8 md:py-8"><Outlet /></main>
    </div>
  )
}

function Badge({ n }: { n: number }) {
  if (!n) return null
  return <span className="ml-auto grid min-w-5 place-items-center rounded-full bg-surface-muted px-1.5 text-label-12 text-muted-foreground">{n}</span>
}

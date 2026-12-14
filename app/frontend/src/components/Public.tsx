import { Image } from 'lucide-react'
import { useState, type ReactNode } from 'react'
import { Link, NavLink } from 'react-router-dom'
import { buttonClass } from './ui'
import { Logo, ThemeButton } from './AppShell'
import clsx from 'clsx'

export const wrap = 'mx-auto max-w-[1120px] px-4 md:px-6'
const NAV = [['/programs', 'Programs'], ['/admissions', 'Admissions'], ['/news', 'News'], ['/campus', 'Campus'], ['/contact', 'Contact'], ['/handbook', 'Handbook']] as const
const FOOT = [...NAV.slice(0, 5), ['/calendar', 'Calendar'], NAV[5]] as const

/** A photo from /public/photos. A missing file shows a quiet block, not a broken image. */
export function Photo({ name, alt, className, priority = false }: { name: string; alt: string; className?: string; priority?: boolean }) {
  const [failed, setFailed] = useState(false)
  if (failed) return <div role="img" aria-label={alt} className={clsx('grid aspect-[3/2] w-full place-items-center bg-surface-muted text-muted-foreground', className)}><Image aria-hidden className="size-8" /></div>
  return <img src={`/photos/${name}.webp`} alt={alt} width={720} height={480} loading={priority ? 'eager' : 'lazy'} decoding="async" onError={() => setFailed(true)} className={clsx('aspect-[3/2] w-full object-cover', className)} />
}

export function PublicShell({ children }: { children: ReactNode }) {
  return (
    <div className="min-h-screen bg-background">
      <a href="#main" className="sr-only z-50 rounded-md bg-surface px-4 py-2 text-label-14 text-foreground shadow-md focus:not-sr-only focus:fixed focus:left-4 focus:top-4">Skip to the main content</a>
      <header className="sticky top-0 z-40 border-b border-border bg-surface">
        <div className="mx-auto flex h-16 max-w-[1440px] items-center justify-between gap-2 px-4 md:px-6">
          <Link to="/"><Logo compactOnSmallScreen /></Link>
          <nav aria-label="Public site" className="hidden items-center gap-1 md:flex">
            {NAV.map(([to, label]) => <NavLink key={to} to={to} className={({ isActive }) => clsx('rounded-md px-3 py-2 text-label-14', isActive ? 'bg-primary-subtle text-primary-subtle-foreground' : 'text-foreground hover:bg-surface-muted')}>{label}</NavLink>)}
          </nav>
          <div className="flex items-center gap-2"><ThemeButton /><Link to="/login" className={buttonClass('primary')}>Log in</Link></div>
        </div>
        <nav aria-label="Public site, short" className="flex gap-1 overflow-x-auto border-t border-border px-4 py-1 md:hidden">
          {NAV.map(([to, label]) => <NavLink key={to} to={to} className={({ isActive }) => clsx('shrink-0 rounded-md px-3 py-2 text-label-14', isActive ? 'bg-primary-subtle text-primary-subtle-foreground' : 'text-foreground')}>{label}</NavLink>)}
        </nav>
      </header>
      <main id="main" tabIndex={-1} className="outline-none">{children}</main>
      <footer className="border-t border-border bg-surface">
        <div className={`${wrap} flex flex-wrap items-center justify-between gap-3 py-6 text-body-12 text-muted-foreground`}>
          <p>Thales University is fictional. This is a student prototype with sample data.</p>
          <p className="flex flex-wrap gap-x-4 gap-y-1">{FOOT.map(([to, label]) => <Link key={to} to={to} className="text-primary underline">{label}</Link>)}</p>
        </div>
      </footer>
    </div>
  )
}

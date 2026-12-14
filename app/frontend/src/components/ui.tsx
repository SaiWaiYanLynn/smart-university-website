import clsx from 'clsx'
import { AlertCircle, ArrowLeft, CheckCircle2, Info, TriangleAlert, X } from 'lucide-react'
import { useEffect, useId, useRef, type ButtonHTMLAttributes, type InputHTMLAttributes, type ReactNode } from 'react'
import { Link } from 'react-router-dom'
import { ApiError } from '../lib/api'

/* ---------- Button ---------- */
type Variant = 'primary' | 'outline' | 'accent' | 'destructive' | 'ghost'
const VARIANTS: Record<Variant, string> = {
  primary: 'bg-primary text-primary-foreground hover:bg-primary-hover',
  outline: 'border border-border-strong bg-surface text-foreground hover:bg-surface-muted',
  accent: 'bg-accent text-accent-foreground hover:bg-accent-hover',
  destructive: 'bg-destructive text-destructive-foreground hover:bg-destructive-hover',
  ghost: 'text-foreground hover:bg-surface-muted',
}
export const buttonClass = (variant: Variant = 'primary', size: 'md' | 'sm' = 'md') =>
  clsx(
    'inline-flex items-center justify-center gap-2 rounded-md font-semibold transition-colors duration-150 ease-standard disabled:cursor-not-allowed disabled:opacity-50',
    size === 'md' ? 'min-h-10 px-4 text-label-14 pointer-coarse:min-h-11' : 'min-h-8 px-3 text-label-12 pointer-coarse:min-h-11',
    VARIANTS[variant],
  )

export function Button({ variant = 'primary', size = 'md', className, ...rest }: ButtonHTMLAttributes<HTMLButtonElement> & { variant?: Variant; size?: 'md' | 'sm' }) {
  return <button {...rest} className={clsx(buttonClass(variant, size), className)} />
}

/* ---------- Card, stat card, pill ---------- */
export function Card({ className, children }: { className?: string; children: ReactNode }) {
  return <section className={clsx('card-enter rounded-lg border border-border bg-surface shadow-sm', className)}>{children}</section>
}

export function StatCard({ label, value, note, tone = 'plain', to }: { label: string; value: string; note: string; tone?: 'plain' | 'primary'; to?: string }) {
  const box = clsx('card-enter block rounded-lg border p-4 sm:p-6', tone === 'primary' ? 'border-border bg-primary-subtle' : 'border-border bg-surface')
  const content = (
    <>
      <p className="text-body-12 text-muted-foreground">{label}</p>
      <p className="mt-1 text-heading-24 text-foreground sm:text-heading-32">{value}</p>
      <p className="mt-1 text-body-12 text-muted-foreground sm:text-body-14">{note}</p>
    </>
  )
  return to ? <Link to={to} className={clsx(box, 'card-interactive hover:border-primary')}>{content}</Link> : <div className={box}>{content}</div>
}

export type Tone = 'success' | 'warning' | 'info' | 'neutral' | 'destructive'
const TONES: Record<Tone, string> = {
  success: 'bg-success-subtle text-success-subtle-foreground',
  warning: 'bg-warning-subtle text-warning-subtle-foreground',
  info: 'bg-info-subtle text-info-subtle-foreground',
  neutral: 'bg-surface-muted text-muted-foreground',
  destructive: 'bg-destructive-subtle text-destructive-subtle-foreground',
}
export function StatusPill({ tone, children }: { tone: Tone; children: ReactNode }) {
  return <span className={clsx('inline-flex items-center rounded-full px-2 py-0.5 text-label-12', TONES[tone])}>{children}</span>
}

/* ---------- Banner ---------- */
const BANNERS = {
  info: { box: 'border-info bg-info-subtle text-info-subtle-foreground', icon: Info },
  error: { box: 'border-destructive bg-destructive-subtle text-destructive-subtle-foreground', icon: AlertCircle },
  success: { box: 'border-success bg-success-subtle text-success-subtle-foreground', icon: CheckCircle2 },
  warning: { box: 'border-warning bg-warning-subtle text-warning-subtle-foreground', icon: TriangleAlert },
}
export function Banner({ tone = 'info', title, children, className }: { tone?: keyof typeof BANNERS; title: string; children?: ReactNode; className?: string }) {
  const { box, icon: Icon } = BANNERS[tone]
  return (
    <div role={tone === 'error' ? 'alert' : 'status'} className={clsx('flex gap-3 rounded-md border p-4', box, className)}>
      <Icon aria-hidden className="mt-0.5 size-5 shrink-0" />
      <div>
        <p className="text-label-14">{title}</p>
        {children && <div className="text-body-14 text-foreground">{children}</div>}
      </div>
    </div>
  )
}

/* ---------- Text field ---------- */
export function TextField({ label, hint, error, trailing, className, ...rest }: InputHTMLAttributes<HTMLInputElement> & { label: string; hint?: string; error?: string; trailing?: ReactNode }) {
  const id = useId()
  return (
    <div className={className}>
      <label htmlFor={id} className="text-label-14 text-foreground">{label}</label>
      <div className="relative mt-1.5">
        <input
          id={id}
          aria-invalid={Boolean(error)}
          aria-describedby={error || hint ? `${id}-note` : undefined}
          {...rest}
          className={clsx('block min-h-10 w-full rounded-md border bg-surface px-3 text-body-14 text-foreground placeholder:text-muted-foreground', error ? 'border-destructive pr-20' : 'border-border-strong', trailing && !error && 'pr-12')}
        />
        {(trailing || error) && (
          <div className="absolute inset-y-0 right-2 flex items-center gap-1.5">
            {trailing}
            {error && <AlertCircle aria-hidden className="size-4 text-destructive" />}
          </div>
        )}
      </div>
      {(error || hint) && <p id={`${id}-note`} className={clsx('mt-1.5 text-body-12', error ? 'text-destructive' : 'text-muted-foreground')}>{error ?? hint}</p>}
    </div>
  )
}

/* ---------- Filter chips ---------- */
export function FilterChips<K extends string>({ items, value, onChange, label }: { items: { key: K; label: string; count?: number }[]; value: K; onChange: (k: K) => void; label: string }) {
  return (
    <div role="group" aria-label={label} className="flex flex-wrap gap-2">
      {items.map((it) => {
        const on = it.key === value
        return (
          <button key={it.key} type="button" aria-pressed={on} onClick={() => onChange(it.key)}
            className={clsx('inline-flex min-h-8 items-center gap-2 rounded-full border px-3 text-label-14 transition-colors', on ? 'border-primary bg-primary text-primary-foreground' : 'border-border-strong bg-surface text-foreground hover:bg-surface-muted')}>
            {it.label}
            {it.count !== undefined && <span className={clsx('inline-flex min-w-5 items-center justify-center rounded-full px-1.5 text-label-12', on ? 'bg-primary-foreground text-primary' : 'bg-surface-muted text-muted-foreground')}>{it.count}</span>}
          </button>
        )
      })}
    </div>
  )
}

/* ---------- Dialog ---------- */
export function Dialog({ open, title, onClose, children, actions }: { open: boolean; title: string; onClose: () => void; children: ReactNode; actions: ReactNode }) {
  const ref = useRef<HTMLDivElement>(null)
  useEffect(() => {
    if (!open) return
    const prev = document.activeElement as HTMLElement | null
    ref.current?.querySelector<HTMLElement>('button[data-autofocus]')?.focus()
    const onKey = (e: KeyboardEvent) => {
      if (e.key === 'Escape') onClose()
      if (e.key === 'Tab' && ref.current) {
        const f = ref.current.querySelectorAll<HTMLElement>('button, [href], input')
        if (f.length === 0) return
        const first = f[0], last = f[f.length - 1]
        if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus() }
        else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus() }
      }
    }
    document.addEventListener('keydown', onKey)
    return () => { document.removeEventListener('keydown', onKey); prev?.focus() }
  }, [open, onClose])
  if (!open) return null
  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4" style={{ background: 'var(--scrim)' }} onMouseDown={(e) => { if (e.target === e.currentTarget) onClose() }}>
      <div ref={ref} role="dialog" aria-modal="true" aria-label={title} className="w-full max-w-md rounded-lg bg-surface p-6 shadow-md">
        <div className="flex items-start justify-between gap-4">
          <h2 className="text-heading-20 text-foreground">{title}</h2>
          <button type="button" aria-label="Close" onClick={onClose} className="rounded-md p-1 text-foreground hover:bg-surface-muted"><X className="size-5" /></button>
        </div>
        <div className="mt-3 text-body-14 text-muted-foreground">{children}</div>
        <div className="mt-6 flex flex-wrap justify-end gap-2">{actions}</div>
      </div>
    </div>
  )
}

/* ---------- Page parts ---------- */
export function BackLink({ to, children }: { to: string; children: ReactNode }) {
  return (
    <Link to={to} className={buttonClass('ghost')}>
      <ArrowLeft className="size-4 shrink-0" aria-hidden />
      {children}
    </Link>
  )
}

export function PageHeader({ title, subtitle, action }: { title: string; subtitle?: string; action?: ReactNode }) {
  return (
    <div className="flex flex-wrap items-start justify-between gap-4">
      <div>
        <h1 className="text-heading-32 text-foreground">{title}</h1>
        {subtitle && <p className="mt-1 text-body-16 text-muted-foreground">{subtitle}</p>}
      </div>
      {action}
    </div>
  )
}

export function Skeleton({ className }: { className?: string }) {
  return <div aria-hidden className={clsx('animate-pulse rounded-md bg-surface-muted', className)} />
}

export function LoadingBlock({ rows = 3, label = 'Loading' }: { rows?: number; label?: string }) {
  return (
    <div role="status" aria-label={label} className="space-y-3">
      {Array.from({ length: rows }, (_, i) => <Skeleton key={i} className="h-12 w-full" />)}
      <span className="sr-only">{label}</span>
    </div>
  )
}

export function ErrorState({ error, onRetry }: { error: unknown; onRetry?: () => void }) {
  const message = error instanceof ApiError ? error.message : 'Something went wrong. Try again.'
  return (
    <Banner tone="error" title="We could not load this page">
      <p>{message}</p>
      {onRetry && <Button variant="outline" size="sm" className="mt-3" onClick={onRetry}>Try again</Button>}
    </Banner>
  )
}

export function EmptyState({ title, children }: { title: string; children?: ReactNode }) {
  return (
    <div className="card-enter rounded-lg border border-dashed border-border-strong bg-surface p-8 text-center">
      <p className="text-label-16 text-foreground">{title}</p>
      {children && <div className="mt-1 text-body-14 text-muted-foreground">{children}</div>}
    </div>
  )
}

export function DemoLabel() {
  return <span className="rounded-full border border-border-strong px-2 py-0.5 text-label-12 text-muted-foreground">Demonstration with sample data</span>
}

/* ---------- Tables ---------- */
export function TableWrap({ children }: { children: ReactNode }) {
  return <div className="card-enter overflow-x-auto rounded-lg border border-border bg-surface shadow-sm"><table className="w-full border-collapse text-left">{children}</table></div>
}
export const Th = ({ children }: { children?: ReactNode }) => <th scope="col" className="bg-surface-muted px-4 py-3 text-overline-12 text-muted-foreground">{children}</th>
export const Td = ({ children, className }: { children?: ReactNode; className?: string }) => <td className={clsx('border-t border-border px-4 py-3 text-body-14 text-foreground', className)}>{children}</td>

/* A table from 768 px up. A list of cards on a phone, so nothing scrolls sideways. The first column is the title of a card. */
export interface Column<T> { header: string; cell: (row: T) => ReactNode; className?: string }

export function ResponsiveTable<T>({ columns, rows, rowKey, onRowClick }: { columns: Column<T>[]; rows: T[]; rowKey: (row: T) => string | number; onRowClick?: (row: T) => void }) {
  const [first, ...rest] = columns
  return (
    <>
      <div className="hidden md:block">
        <TableWrap>
          <thead><tr>{columns.map((c) => <Th key={c.header}>{c.header}</Th>)}</tr></thead>
          <tbody>
            {rows.map((r) => (
              <tr key={rowKey(r)} className={onRowClick ? 'cursor-pointer hover:bg-surface-muted' : undefined} onClick={onRowClick ? () => onRowClick(r) : undefined}>
                {columns.map((c) => <Td key={c.header} className={c.className}>{c.cell(r)}</Td>)}
              </tr>
            ))}
          </tbody>
        </TableWrap>
      </div>
      <ul className="space-y-3 md:hidden">
        {rows.map((r) => (
          <li key={rowKey(r)} onClick={onRowClick ? () => onRowClick(r) : undefined} className={clsx('card-enter rounded-lg border border-border bg-surface p-4 shadow-sm', onRowClick && 'card-interactive')}>
            <div className="text-label-14 text-foreground">{first.cell(r)}</div>
            <dl className="mt-3 space-y-2">
              {rest.map((c) => (
                <div key={c.header} className="flex items-start justify-between gap-4 text-body-14">
                  <dt className="shrink-0 text-muted-foreground">{c.header}</dt>
                  <dd className="min-w-0 text-right text-foreground">{c.cell(r)}</dd>
                </div>
              ))}
            </dl>
          </li>
        ))}
      </ul>
    </>
  )
}

import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { Bell, ChevronRight } from 'lucide-react'
import { useState } from 'react'
import { Link } from 'react-router-dom'
import clsx from 'clsx'
import { Button, EmptyState, ErrorState, FilterChips, LoadingBlock, PageHeader } from '../components/ui'
import { api } from '../lib/api'
import type { NotificationItem } from '../lib/types'

type Tab = 'all' | 'unread'

export default function Notifications() {
  const [tab, setTab] = useState<Tab>('all')
  const qc = useQueryClient()
  const q = useQuery({ queryKey: ['notifications'], queryFn: () => api<{ items: NotificationItem[]; unread: number }>('/notifications') })
  const readAll = useMutation({ mutationFn: () => api('/notifications/read-all', { method: 'POST' }), onSuccess: () => qc.invalidateQueries({ queryKey: ['notifications'] }) })
  const readOne = useMutation({ mutationFn: (id: number) => api(`/notifications/${id}/read`, { method: 'POST' }), onSuccess: () => qc.invalidateQueries({ queryKey: ['notifications'] }) })
  const items = (q.data?.items ?? []).filter((n) => tab === 'all' || !n.read)
  return (
    <div>
      <PageHeader title="Notifications" subtitle="Messages about your requests, bookings and payments."
        action={<Button variant="outline" onClick={() => readAll.mutate()} disabled={!q.data?.unread || readAll.isPending}>Mark all as read</Button>} />
      <div className="mt-6"><FilterChips<Tab> label="Filter notifications" value={tab} onChange={setTab} items={[{ key: 'all', label: 'All', count: q.data?.items.length }, { key: 'unread', label: 'Unread', count: q.data?.unread }]} /></div>
      <div className="mt-4 space-y-3">
        {q.isError ? <ErrorState error={q.error} onRetry={() => void q.refetch()} /> : !q.data ? <LoadingBlock rows={3} label="Loading your notifications" /> : items.length === 0 ? (
          <EmptyState title={tab === 'unread' ? 'All messages are read' : 'No messages yet'}>New messages about your requests, bookings and payments show here.</EmptyState>
        ) : items.map((n) => (
          <article key={n.id} className={clsx('card-enter relative flex gap-4 rounded-lg border p-4', n.read ? 'border-border bg-surface' : 'border-border bg-primary-subtle', n.link && 'hover:border-primary')}>
            <span aria-hidden className="grid size-10 shrink-0 place-items-center rounded-md bg-surface text-primary"><Bell className="size-5" /></span>
            <div className="min-w-0 flex-1">
              <div className="flex items-start justify-between gap-3"><h2 className="text-label-14 text-foreground">{n.link ? <Link to={n.link} onClick={() => { if (!n.read) readOne.mutate(n.id) }} className="after:absolute after:inset-0">{n.title}</Link> : n.title}</h2><span className="flex items-center gap-2 whitespace-nowrap text-body-12 text-muted-foreground">{n.when}{!n.read && <><span aria-hidden className="size-2 rounded-full bg-primary" /><span className="sr-only">Unread</span></>}{n.link && <ChevronRight aria-hidden className="size-4" />}</span></div>
              <p className="mt-1 text-body-14 text-muted-foreground">{n.body}</p>
            </div>
          </article>
        ))}
      </div>
    </div>
  )
}

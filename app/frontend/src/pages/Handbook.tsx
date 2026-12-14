import { useQuery } from '@tanstack/react-query'
import { useEffect, useState } from 'react'
import { Link, useLocation } from 'react-router-dom'
import { ThemeButton } from '../components/AppShell'
import { BackLink, buttonClass, Card, EmptyState, ErrorState, FilterChips, LoadingBlock } from '../components/ui'
import { api } from '../lib/api'
import { useAuth } from '../lib/auth'
import type { Handbook as Data } from '../lib/types'

export default function Handbook() {
  const { user } = useAuth()
  const { hash } = useLocation()
  const q = useQuery({ queryKey: ['handbook'], queryFn: () => api<Data>('/handbook') })
  useEffect(() => { if (hash && q.data) document.getElementById(hash.slice(1))?.scrollIntoView() }, [hash, q.data])
  const [search, setSearch] = useState('')
  const [chapter, setChapter] = useState('All')
  const all = q.data?.sections ?? []
  const words = search.toLowerCase().split(/\s+/).filter(Boolean)
  const sections = all.filter((s) => (chapter === 'All' || s.chapter === chapter) && words.every((w) => `${s.number} ${s.title} ${s.text}`.toLowerCase().includes(w)))
  const chapters = [...new Set(sections.map((s) => s.chapter))]
  const allChapters = [...new Set(all.map((s) => s.chapter))]
  const content = (
    <>
      <h1 className="text-heading-32 text-foreground">Student Handbook 2026</h1>
      <p className="mt-1 text-body-16 text-muted-foreground">Find Thales University policies and the sections the assistant cites in its answers.</p>
      {q.data && (
        <div className="mt-6 space-y-3">
          <input type="search" aria-label="Search the handbook" placeholder="Search the rules, for example refund or attendance" value={search} onChange={(e) => setSearch(e.target.value)}
            className="min-h-10 w-full rounded-md border border-border-strong bg-surface px-3 text-body-14 text-foreground placeholder:text-muted-foreground" />
          <FilterChips<string> label="Filter by chapter" value={chapter} onChange={setChapter} items={[{ key: 'All', label: 'All chapters' }, ...allChapters.map((c) => ({ key: c, label: c }))]} />
          <p aria-live="polite" className="text-body-14 text-muted-foreground">{sections.length === 0 ? '' : `${sections.length} of ${all.length} sections`}</p>
        </div>
      )}
      {q.data && sections.length === 0 && <div className="mt-4"><EmptyState title="No section matches">Try one word, for example fee, exam or library.</EmptyState></div>}
      {q.isError ? <div className="mt-6"><ErrorState error={q.error} onRetry={() => void q.refetch()} /></div> : !q.data ? <div className="mt-6"><LoadingBlock rows={4} label="Loading the handbook" /></div> : chapters.map((ch) => (
        <section key={ch} className="mt-8">
          <h2 className="text-heading-20 text-foreground">{ch}</h2>
          <div className="mt-3 space-y-3">
            {sections.filter((s) => s.chapter === ch).map((s) => (
              <Card key={s.number} className="p-4">
                <div id={`s-${s.number}`} className={hash === `#s-${s.number}` ? 'scroll-mt-24 border-l-4 border-primary pl-3' : 'scroll-mt-24'}>
                  <h3 className="text-label-16 text-foreground">{s.number} {s.title}</h3>
                  <p className="mt-2 text-body-14 text-foreground">{s.text}</p>
                </div>
              </Card>
            ))}
          </div>
        </section>
      ))}
    </>
  )

  if (user) return <div className="max-w-[760px]">{content}</div>

  return (
    <div className="min-h-screen bg-background">
      <header className="sticky top-0 z-40 border-b border-border bg-surface">
        <div className="mx-auto flex h-16 max-w-[1440px] items-center justify-between gap-2 px-4 md:px-6">
          <BackLink to="/">Back to home</BackLink>
          <div className="flex items-center gap-2">
            <ThemeButton />
            <Link to="/login" className={buttonClass('primary')}>Log in</Link>
          </div>
        </div>
      </header>
      <main className="mx-auto max-w-[760px] px-4 py-10">{content}</main>
    </div>
  )
}

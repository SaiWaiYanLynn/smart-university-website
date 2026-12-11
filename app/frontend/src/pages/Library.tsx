import { keepPreviousData, useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { useState } from 'react'
import { Banner, Button, Dialog, EmptyState, ErrorState, LoadingBlock, PageHeader, ResponsiveTable, StatusPill } from '../components/ui'
import { api, ApiError } from '../lib/api'
import type { Library as LibraryData, Loan } from '../lib/types'

export default function Library() {
  const qc = useQueryClient()
  const [search, setSearch] = useState('')
  const [chosen, setChosen] = useState<Loan | null>(null)
  const q = useQuery({ queryKey: ['library', search], queryFn: () => api<LibraryData>(`/library?q=${encodeURIComponent(search)}`), placeholderData: keepPreviousData })
  const renew = useMutation({
    mutationFn: (id: number) => api<{ message: string }>(`/library/loans/${id}/renew`, { method: 'POST' }),
    onSettled: async () => { setChosen(null); await Promise.all(['library', 'dashboard', 'notifications'].map((k) => qc.invalidateQueries({ queryKey: [k] }))) },
  })
  if (q.isError) return <ErrorState error={q.error} onRetry={() => void q.refetch()} />
  if (!q.data) return <LoadingBlock rows={5} label="Loading the library" />
  const { loans, books } = q.data
  return (
    <div>
      <PageHeader title="Library" subtitle="Your loans and the catalogue. Open Monday to Friday, 08:00 to 20:00." />
      <h2 className="mt-8 text-heading-24 text-foreground">My loans</h2>
      <p className="mt-1 text-body-14 text-muted-foreground">You can renew a loan two times if no other person waits for the book. A late book costs 5 THB a day.</p>
      {renew.isSuccess && <Banner tone="success" title="Loan renewed" className="mt-3"><p>{renew.data.message}</p></Banner>}
      {renew.isError && <Banner tone="error" title="Nothing was changed" className="mt-3"><p>{renew.error instanceof ApiError ? renew.error.message : 'Try again.'}</p></Banner>}
      <div className="mt-3">
        {loans.length === 0 ? <EmptyState title="No book on loan">Books that you borrow at the desk show here.</EmptyState> : (
          <ResponsiveTable rows={loans} rowKey={(l) => l.id} columns={[
            { header: 'Book', cell: (l) => <><span className="block text-label-14 text-foreground">{l.title}</span><span className="block text-body-12 text-muted-foreground">{l.author}</span></> },
            { header: 'Due', cell: (l) => l.due },
            { header: 'Renewal', cell: (l) => l.refusal ? <span className="text-body-12 text-muted-foreground">{l.refusal}</span> : <Button variant="outline" size="sm" aria-label={`Renew ${l.title}`} onClick={() => { renew.reset(); setChosen(l) }}>Renew</Button> }]} />
        )}
      </div>

      <h2 className="mt-10 text-heading-24 text-foreground">Catalogue</h2>
      <input type="search" aria-label="Search the catalogue" placeholder="Search by title, author or subject" value={search} onChange={(e) => setSearch(e.target.value)}
        className="mt-3 min-h-10 w-full rounded-md border border-border-strong bg-surface px-3 text-body-14 text-foreground placeholder:text-muted-foreground sm:w-96" />
      <div className="mt-3">
        {books.length === 0 ? <EmptyState title="No book matches">Try a shorter word, or a subject such as algorithms.</EmptyState> : (
          <ResponsiveTable rows={books} rowKey={(b) => b.id} columns={[
            { header: 'Title', cell: (b) => b.title }, { header: 'Author', cell: (b) => <span className="text-muted-foreground">{b.author}</span> },
            { header: 'Copies', cell: (b) => <StatusPill tone={b.available > 0 ? 'success' : 'neutral'}>{b.available > 0 ? `${b.available} of ${b.copies} available` : 'All on loan'}</StatusPill> }]} />
        )}
      </div>

      <Dialog open={chosen !== null} title="Renew this loan?" onClose={() => setChosen(null)}
        actions={<>
          <Button variant="outline" data-autofocus onClick={() => setChosen(null)}>Not now</Button>
          <Button disabled={renew.isPending} onClick={() => chosen && renew.mutate(chosen.id)}>Confirm</Button>
        </>}>
        <p>{chosen?.title}, due {chosen?.due}. The loan runs for 14 more days.</p>
      </Dialog>
    </div>
  )
}

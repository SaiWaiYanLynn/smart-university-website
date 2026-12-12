import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { useState } from 'react'
import { Link } from 'react-router-dom'
import { Composer, MessageList, TracePanel } from '../components/Chat'
import { Banner, Button } from '../components/ui'
import { api, ApiError, dropSession, tokenStore } from '../lib/api'
import { withThinkingTime } from '../lib/assistant'
import type { ChatMessage, Thread } from '../lib/types'

const SUGGESTIONS = ['I need a study room for my group on Thursday afternoon', 'How much do I still owe this semester?', 'What documents do I need for my visa renewal?', 'I need 2 copies of my transcript', 'What class do I have next?']

async function upload(file: File): Promise<number> {
  const form = new FormData()
  form.append('file', file)
  const res = await fetch('/api/files', { method: 'POST', headers: { Authorization: `Bearer ${tokenStore.get()}` }, body: form })
  const data = await res.json().catch(() => null)
  if (res.status === 401) dropSession()
  if (!res.ok) throw new ApiError(res.status, typeof data?.detail === 'string' ? data.detail : 'The photo was not sent.', data?.detail)
  return data.id as number
}

export default function Assistant({ compact = false }: { compact?: boolean }) {
  const qc = useQueryClient()
  const [error, setError] = useState<string | null>(null)
  const [draft, setDraft] = useState<ChatMessage | null>(null)
  const q = useQuery({
    queryKey: ['assistant'],
    queryFn: () => api<Thread>('/assistant'),
    refetchInterval: (query) => (query.state.data?.conversation.owner === 'assistant' ? false : 3000),
  })
  const send = useMutation({
    mutationFn: ({ text, file }: { text: string; file: File | null }) => {
      const request = async () => {
        const file_id = file ? await upload(file) : null
        return api('/assistant/messages', { method: 'POST', body: { text, file_id } })
      }
      return q.data?.conversation.owner === 'assistant' ? withThinkingTime(request) : request()
    },
    onMutate: ({ text, file }) => {
      setError(null)
      setDraft({ id: -1, sender: 'user', sender_name: null, body: text || 'Here is my payment slip.', at: '', time: '', day: q.data?.messages.at(-1)?.day ?? '', file: null, trace: null, mode: null, pending: false, kind: null })
      return { file }
    },
    onSuccess: async () => {
      const views = ['assistant', 'dashboard', 'bookings', 'booking', 'rooms', 'requests', 'request', 'fees', 'library', 'notifications']
      await Promise.all(views.map((view) => qc.invalidateQueries({ queryKey: [view] })))
    },
    onError: (e) => setError(e instanceof ApiError ? e.message : 'The message was not sent. Try again.'),
    onSettled: () => setDraft(null),
  })

  const t = q.data
  const messages = [...(t?.messages ?? []), ...(draft ? [draft] : [])]
  const paused = t && t.conversation.owner !== 'assistant'
  const lastTrace = [...(t?.messages ?? [])].reverse().find((m) => m.sender === 'assistant' && m.trace)?.trace

  const chat = (
    <section aria-label="Chat with the assistant" className={`flex min-w-0 flex-col ${compact ? 'min-h-0 flex-1' : 'card-enter min-h-[560px] rounded-lg border border-border bg-surface shadow-sm lg:h-[calc(100vh-190px)]'}`}>
      {!compact && <header className="flex items-start justify-between gap-3 border-b border-border px-4 py-3 md:px-6">
        <div><p className="text-label-16 text-foreground">Thales Assistant</p><p className="text-body-12 text-muted-foreground">Answers come from the University's own records and rules.</p></div>
        <span className="rounded-full bg-primary-subtle px-2 py-0.5 text-label-12 text-primary-subtle-foreground">Assistant</span>
      </header>}
      {q.isError ? (
        <div className="p-6"><Banner tone="error" title="We could not load the chat"><p>{q.error instanceof ApiError ? q.error.message : 'Try again.'}</p><Button variant="outline" size="sm" className="mt-3" onClick={() => void q.refetch()}>Try again</Button></Banner></div>
      ) : !t ? (
        <div className="flex-1 p-6"><p role="status" className="text-body-14 text-muted-foreground">Loading the chat</p></div>
      ) : (
        <MessageList messages={messages} typing={send.isPending && !paused} empty={
          <div className="max-w-sm text-center">
            <p className="text-heading-20 text-foreground">How can I help?</p>
            <p className="mt-1 text-body-14 text-muted-foreground">Book a room, request a document, check your fees or ask about a rule. Type yes to confirm a change.</p>
            <div className="mt-4 flex flex-col gap-2">{SUGGESTIONS.map((s) => <button key={s} type="button" onClick={() => send.mutate({ text: s, file: null })} className="rounded-md border border-border-strong px-3 py-2 text-left text-body-14 text-foreground hover:bg-surface-muted">{s}</button>)}</div>
          </div>} />
      )}
      {error && <div className="px-4 pb-2"><Banner tone="error" title="The message was not sent"><p>{error}</p></Banner></div>}
      {paused && (
        <div className="px-4 pb-2"><Banner tone="info" title={t.conversation.owner === 'staff' ? `${t.conversation.staff_name ?? 'A staff member'} is handling this conversation` : 'Your slip is waiting for Student Services'}>
          <p>The assistant is paused. Write here and a staff member reads it. This chat updates by itself.</p></Banner></div>
      )}
      <Composer onSend={(text, file) => send.mutateAsync({ text, file })} disabled={send.isPending || !t} allowPhoto sampleSlip
        placeholder={compact ? 'Your message' : 'Ask about rooms, documents, fees or rules'} note={paused ? undefined : 'Send a photo of your payment slip and a staff member will check it.'} />
    </section>
  )

  if (compact) return chat

  return (
    <div>
      <h1 className="sr-only">Ask the assistant</h1>
      <div className="grid gap-6 lg:grid-cols-[minmax(0,1fr)_280px]">
        {chat}
        <aside className="space-y-4" aria-label="Details">
          <TracePanel trace={lastTrace} />
          <p className="text-body-12 text-muted-foreground">Every change asks for your yes first. <Link to="/bookings" className="text-primary underline">My bookings</Link> shows the result.</p>
        </aside>
      </div>
    </div>
  )
}

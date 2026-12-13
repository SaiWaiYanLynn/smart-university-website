import clsx from 'clsx'
import { Bot, CheckCircle2, Paperclip, Send, X } from 'lucide-react'
import { useEffect, useId, useRef, useState, type FormEvent, type ReactNode } from 'react'
import { Link } from 'react-router-dom'
import { tokenStore } from '../lib/api'
import type { ChatMessage, TraceStep } from '../lib/types'
import { Button } from './ui'

/* A picture that needs the token, so it is loaded with fetch and shown from a blob address. */
export function AuthImage({ id, alt, className }: { id: number; alt: string; className?: string }) {
  const [src, setSrc] = useState<string | null>(null)
  const [failed, setFailed] = useState(false)
  useEffect(() => {
    let url: string | null = null
    let live = true
    fetch(`/api/files/${id}`, { headers: { Authorization: `Bearer ${tokenStore.get()}` } })
      .then((r) => (r.ok ? r.blob() : Promise.reject(new Error('bad'))))
      .then((b) => { if (live) { url = URL.createObjectURL(b); setSrc(url) } })
      .catch(() => live && setFailed(true))
    return () => { live = false; if (url) URL.revokeObjectURL(url) }
  }, [id])
  if (failed) return <span className="text-body-12 text-muted-foreground">The photo cannot be shown.</span>
  if (!src) return <span className="block h-32 w-48 animate-pulse rounded-md bg-surface-muted" aria-label="Loading the photo" />
  return <img src={src} alt={alt} className={className} />
}

function BotAvatar({ thinking = false }: { thinking?: boolean }) {
  return (
    <span aria-hidden="true" className={clsx('grid size-8 shrink-0 place-items-center rounded-full border border-border bg-primary-subtle text-primary-subtle-foreground', thinking && 'motion-safe:animate-pulse')}>
      <Bot className="size-5" />
    </span>
  )
}

function Thinking() {
  return (
    <div role="status" aria-label="The assistant is thinking" className="chat-message-enter flex items-start gap-2">
      <BotAvatar thinking />
      <div className="flex min-h-8 flex-wrap items-center gap-x-2 gap-y-1 rounded-lg border border-border bg-surface px-3 py-1.5 text-body-12 text-muted-foreground" aria-hidden="true">
        <span>Thinking…</span>
        <span className="inline-flex items-center gap-1">
          {[0, 1, 2].map((dot) => <span key={dot} className="chat-typing-dot size-1.5 rounded-full bg-primary" />)}
        </span>
      </div>
    </div>
  )
}

function Bubble({ m }: { m: ChatMessage }) {
  if (m.sender === 'system') {
    return <p className="mx-auto max-w-[80%] rounded-md bg-surface-muted px-3 py-2 text-center text-body-12 text-muted-foreground">{m.body}</p>
  }
  const mine = m.sender === 'user'
  const staff = m.sender === 'staff'
  const assistant = m.sender === 'assistant'
  return (
    <div className="flex items-start gap-2">
      {assistant && <BotAvatar />}
      <div className={clsx('flex min-w-0 flex-1 flex-col', mine ? 'items-end' : 'items-start')}>
        {assistant && <span className="sr-only">Thales Assistant</span>}
        {staff && <p className="mb-1 text-body-12 text-muted-foreground">{m.sender_name}</p>}
        <div className={clsx('max-w-[85%] rounded-lg px-4 py-3 text-body-14 whitespace-pre-line [overflow-wrap:anywhere]',
          mine ? 'bg-primary text-primary-foreground' : staff ? 'border border-info bg-info-subtle text-foreground' : 'border border-border bg-surface text-foreground',
          m.mode === 'busy' && 'border-warning bg-warning-subtle')}>
          {m.file && <AuthImage id={m.file.id} alt="The photo that was sent" className="mb-2 max-h-56 rounded-md" />}
          {m.body}
          {m.source && <Link to={`/handbook#s-${m.source}`} className="mt-2 block text-label-12 text-primary underline underline-offset-2">Read section {m.source} in the Handbook</Link>}
        </div>
        <p className="mt-1 flex items-center gap-2 text-body-12 text-muted-foreground">
          {m.time}
          {m.channel && m.channel !== 'web' && <span className="rounded-full bg-surface-muted px-2 text-label-12">{m.channel === 'line' ? 'via LINE' : 'via Telegram'}</span>}
          {m.mode === 'scripted' && <span className="rounded-full border border-border-strong px-2 text-label-12">Scripted demonstration</span>}
        </p>
      </div>
    </div>
  )
}

export function MessageList({ messages, typing, empty }: { messages: ChatMessage[]; typing: boolean; empty?: ReactNode }) {
  const end = useRef<HTMLDivElement>(null)
  useEffect(() => { end.current?.scrollIntoView({ block: 'end' }) }, [messages.length, typing])
  if (messages.length === 0 && !typing) return (
    <div className="min-h-0 flex-1 overflow-y-auto overscroll-contain">
      <div className="grid min-h-full place-items-center p-6">{empty}</div>
    </div>
  )
  return (
    // A photo loads after the first scroll and makes the list longer, so scroll again then.
    <div role="log" aria-label="Messages" tabIndex={0} onLoadCapture={() => end.current?.scrollIntoView({ block: 'end' })} className="flex min-h-0 flex-1 flex-col gap-3 overflow-y-auto overscroll-contain p-4 md:p-6">
      {messages.map((m, i) => {
        const divider = m.day !== messages[i - 1]?.day
        return (
          <div key={m.id} className={clsx('flex flex-col gap-3', i === messages.length - 1 && m.sender !== 'system' && 'chat-message-enter')}>
            {divider && <p className="text-center text-body-12 text-muted-foreground">{m.day}</p>}
            <Bubble m={m} />
          </div>
        )
      })}
      {typing && <Thinking />}
      <div ref={end} />
    </div>
  )
}

export interface Pick { file: File | null; preview: string | null }

export function Composer({ onSend, disabled, placeholder, allowPhoto, sampleSlip, note }: {
  onSend: (text: string, file: File | null) => Promise<unknown>
  disabled: boolean
  placeholder: string
  allowPhoto?: boolean
  sampleSlip?: boolean
  note?: string
}) {
  const [text, setText] = useState('')
  const [pick, setPick] = useState<Pick>({ file: null, preview: null })
  const input = useRef<HTMLInputElement>(null)
  const messageId = useId()

  function choose(file: File | null) {
    if (pick.preview) URL.revokeObjectURL(pick.preview)
    setPick(file ? { file, preview: URL.createObjectURL(file) } : { file: null, preview: null })
  }
  async function attachSample() {
    const blob = await (await fetch('/sample-slip.png')).blob()
    choose(new File([blob], 'sample-slip.png', { type: 'image/png' }))
  }
  function submit(e: FormEvent) {
    e.preventDefault()
    if (disabled || (!text.trim() && !pick.file)) return
    const typed = text, picked = pick
    setText('')
    setPick({ file: null, preview: null })
    onSend(typed.trim(), picked.file).then(
      () => { if (picked.preview) URL.revokeObjectURL(picked.preview) },
      () => { setText((now) => now || typed); setPick((now) => (now.file ? now : picked)) }, // give it back
    )
  }
  return (
    <form onSubmit={submit} className="shrink-0 border-t border-border p-3 md:p-4">
      {pick.preview && (
        <div className="mb-3 flex items-center gap-3 rounded-md border border-border bg-surface-muted p-2">
          <img src={pick.preview} alt="The photo that you will send" className="size-14 rounded object-cover" />
          <p className="min-w-0 flex-1 truncate text-body-14 text-foreground">{pick.file?.name}</p>
          <button type="button" aria-label="Remove the photo" onClick={() => choose(null)} className="rounded-md p-1 hover:bg-border"><X className="size-4" /></button>
        </div>
      )}
      <div className="flex items-center gap-2">
        {allowPhoto && (
          <>
            <input ref={input} type="file" accept="image/png,image/jpeg,image/webp" className="sr-only" tabIndex={-1} aria-hidden onChange={(e) => choose(e.target.files?.[0] ?? null)} />
            <button type="button" aria-label="Attach a photo" onClick={() => input.current?.click()} className="grid size-10 shrink-0 place-items-center rounded-md text-foreground hover:bg-surface-muted"><Paperclip className="size-5" /></button>
          </>
        )}
        <label className="sr-only" htmlFor={messageId}>Message</label>
        <input id={messageId} value={text} onChange={(e) => setText(e.target.value)} placeholder={placeholder} maxLength={1000} autoComplete="off"
          className="min-h-10 min-w-0 flex-1 rounded-md border border-border-strong bg-surface px-3 text-body-14 text-foreground placeholder:text-muted-foreground" />
        <Button type="submit" disabled={disabled || (!text.trim() && !pick.file)}><Send className="size-4" aria-hidden />Send</Button>
      </div>
      {(sampleSlip || note) && (
        <p className="mt-2 text-body-12 text-muted-foreground">
          {note}{note && sampleSlip ? ' ' : ''}
          {sampleSlip && <button type="button" onClick={() => void attachSample()} className="text-primary underline underline-offset-2">Attach a sample payment slip</button>}
        </p>
      )}
    </form>
  )
}

export function TracePanel({ trace }: { trace: TraceStep[] | null | undefined }) {
  return (
    <div className="card-enter rounded-lg border border-border bg-surface p-4 shadow-sm">
      <h2 className="text-label-14 text-foreground">What the assistant did</h2>
      {!trace || trace.length === 0 ? (
        <p className="mt-2 text-body-12 text-muted-foreground">The steps of each answer show here.</p>
      ) : (
        <ul className="mt-3 space-y-3">
          {trace.map((s, i) => (
            <li key={i} className="flex items-start gap-2">
              <CheckCircle2 aria-hidden className="mt-0.5 size-4 shrink-0 text-foreground" />
              <div className="min-w-0">
                <span className="inline-block rounded bg-primary-subtle px-1.5 text-label-12 text-primary-subtle-foreground">{s.agent}</span>
                <p className="mt-0.5 text-body-12 text-muted-foreground">{s.text}</p>
              </div>
            </li>
          ))}
        </ul>
      )}
    </div>
  )
}

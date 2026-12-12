import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { Banner, Button, Card, ErrorState, LoadingBlock, PageHeader, StatusPill } from '../components/ui'
import { api, ApiError } from '../lib/api'
import { useAuth } from '../lib/auth'
import { stamp } from '../lib/format'

interface Links { items: { id: number; channel: string; linked_at: string }[]; ready: boolean; line: string; telegram: string }
interface Code { code: string; minutes: number }

export default function Profile() {
  const { user } = useAuth()
  const qc = useQueryClient()
  const links = useQuery({ queryKey: ['links'], queryFn: () => api<Links>('/links') })
  const code = useMutation({ mutationFn: () => api<Code>('/link-code', { method: 'POST' }) })
  const unlink = useMutation({ mutationFn: (id: number) => api(`/links/${id}`, { method: 'DELETE' }), onSuccess: () => qc.invalidateQueries({ queryKey: ['links'] }) })
  if (links.isError) return <ErrorState error={links.error} onRetry={() => void links.refetch()} />
  if (!links.data) return <LoadingBlock rows={4} label="Loading your profile" />
  const l = links.data
  const rows: [string, string][] = user?.role === 'student'
    ? [['Name', user.name], ['Student ID', user.student_no ?? ''], ['Program', `${user.program}, year ${user.year}`], ['Email', user.email]]
    : [['Name', user?.name ?? ''], ['Unit', user?.unit ?? ''], ['Email', user?.email ?? '']]
  return (
    <div>
      <PageHeader title="Profile" subtitle="Your account, and the chat apps that you connected to it." />
      <div className="mt-6 grid gap-6 lg:grid-cols-2">
        <Card className="p-6">
          <h2 className="text-heading-20 text-foreground">Account</h2>
          <dl className="mt-4 grid grid-cols-[120px_1fr] gap-y-3 text-body-14">
            {rows.map(([k, v]) => (<div key={k} className="contents"><dt className="text-muted-foreground">{k}</dt><dd className="text-label-14 text-foreground">{v}</dd></div>))}
          </dl>
        </Card>
        <Card className="p-6">
          <h2 className="text-heading-20 text-foreground">LINE and Telegram</h2>
          <p className="mt-2 text-body-14 text-muted-foreground">Use the same assistant in your chat apps. The chat keeps one history, so a question on LINE shows in the web chat too.</p>
          {!l.ready && <Banner tone="info" title="The chat apps are off on this server" className="mt-4"><p>An administrator has to connect Chatwoot first.</p></Banner>}
          {l.items.length > 0 && (
            <ul className="mt-4 space-y-2">
              {l.items.map((i) => (
                <li key={i.id} className="flex items-center justify-between gap-3 rounded-md border border-border p-3">
                  <span className="text-body-14 text-foreground"><StatusPill tone="success">Linked</StatusPill> <span className="ml-2">{i.channel}</span><span className="block text-body-12 text-muted-foreground">Since {stamp(i.linked_at)}</span></span>
                  <Button variant="outline" size="sm" aria-label={`Unlink ${i.channel}`} disabled={unlink.isPending} onClick={() => unlink.mutate(i.id)}>Unlink</Button>
                </li>
              ))}
            </ul>
          )}
          {code.isError && <Banner tone="error" title="No code was made" className="mt-4"><p>{code.error instanceof ApiError ? code.error.message : 'Try again.'}</p></Banner>}
          {code.data ? (
            <div className="mt-4 rounded-md bg-primary-subtle p-4">
              <p className="text-body-12 text-primary-subtle-foreground">Your code, valid for {code.data.minutes} minutes</p>
              <p aria-label={`Your code is ${code.data.code.split('').join(' ')}`} className="mt-1 text-heading-32 tracking-widest text-primary-subtle-foreground">{code.data.code}</p>
              <ol className="mt-3 list-decimal space-y-1 pl-5 text-body-14 text-foreground">
                <li>Open LINE and the account {l.line}, or open Telegram and the bot {l.telegram}.</li>
                <li>Send this message: <strong>link {code.data.code}</strong></li>
              </ol>
            </div>
          ) : (
            <Button className="mt-4" disabled={!l.ready || code.isPending} onClick={() => code.mutate(undefined, { onSuccess: () => void qc.invalidateQueries({ queryKey: ['links'] }) })}>Get a code</Button>
          )}
        </Card>
      </div>
    </div>
  )
}

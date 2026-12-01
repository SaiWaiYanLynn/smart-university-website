import { useQuery } from '@tanstack/react-query'
import { Banner, Card, ErrorState, LoadingBlock, PageHeader, StatCard, StatusPill, TableWrap, Td, Th } from '../components/ui'
import { api } from '../lib/api'
import { useAuth } from '../lib/auth'
import { thb } from '../lib/format'
import type { Fees as FeesData } from '../lib/types'

export default function Fees() {
  const { user } = useAuth()
  const q = useQuery({ queryKey: ['fees'], queryFn: () => api<FeesData>('/fees') })
  if (q.isError) return <ErrorState error={q.error} onRetry={() => void q.refetch()} />
  if (!q.data) return <LoadingBlock rows={4} label="Loading your fees" />
  const f = q.data
  const paid = f.items.filter((i) => i.status === 'paid').reduce((s, i) => s + i.amount, 0)
  const next = f.items.find((i) => i.status === 'open')
  const bank: [string, string][] = [['Account name', 'Thales University'], ['Bank', 'Example Bank, University branch'], ['Account number', '123-4-56789-0'],
    ['Payment reference', `${user?.student_no}-S1-2026`], ['Amount', thb(next?.amount ?? 0)]]
  return (
    <div>
      <PageHeader title="Fees" subtitle="Your tuition and other charges, and the state of every payment slip." />
      <div className="mt-6 grid gap-4 md:grid-cols-3">
        <StatCard tone="primary" label="Outstanding balance" value={thb(f.balance)} note={f.balance === 0 ? 'Paid. Nothing is due' : f.slip_under_review ? 'Slip under review' : 'No slip sent yet'} />
        <StatCard label="Paid before" value={thb(paid)} note="Earlier semesters" />
        <StatCard label="Next due date" value={next ? next.due : 'None'} note={next ? next.description : 'No open charge'} />
      </div>
      {f.balance > 0 && (
        <>
          <Banner tone="info" title="How to pay" className="mt-6">Transfer the amount to the University account, then send the slip in the chat. A staff member checks every slip.</Banner>
          <Card className="mt-6 p-6">
            <h2 className="text-heading-20 text-foreground">Bank transfer details</h2>
            <dl className="mt-4 grid grid-cols-[160px_1fr] gap-y-2 text-body-14">
              {bank.map(([k, v]) => (<div key={k} className="contents"><dt className="text-muted-foreground">{k}</dt><dd className="text-label-14 text-foreground">{v}</dd></div>))}
            </dl>
            <p className="mt-4 text-body-14 text-muted-foreground">Write the payment reference in the transfer note. The slip must show the amount, the date and the reference.</p>
          </Card>
        </>
      )}
      <h2 className="mt-8 text-heading-24 text-foreground">Charges</h2>
      <div className="mt-3">
        <TableWrap>
          <thead><tr><Th>Item</Th><Th>Due date</Th><Th>Amount</Th><Th>Status</Th></tr></thead>
          <tbody>
            {f.items.map((i) => (
              <tr key={i.id}>
                <Td>{i.description}</Td><Td>{i.due}</Td><Td className="text-muted-foreground">{thb(i.amount)}</Td>
                <Td>{i.status === 'paid' ? <StatusPill tone="success">Paid{i.paid_on ? `, ${i.paid_on}` : ''}</StatusPill> : f.slip_under_review ? <StatusPill tone="info">Slip under review</StatusPill> : <StatusPill tone="warning">Open</StatusPill>}</Td>
              </tr>
            ))}
          </tbody>
        </TableWrap>
      </div>
    </div>
  )
}

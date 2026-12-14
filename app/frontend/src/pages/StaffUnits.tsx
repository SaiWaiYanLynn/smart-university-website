import { useQuery } from '@tanstack/react-query'
import { AssistantLink } from '../components/AssistantPopup'
import { buttonClass, EmptyState, ErrorState, LoadingBlock, PageHeader, ResponsiveTable, StatCard, StatusPill } from '../components/ui'
import { api } from '../lib/api'
import { thb } from '../lib/format'

/* ---------- Unpaid fees, for Finance and Student Services ---------- */
interface FeeRow { name: string; student_no: string; amount: number; description: string; due: string; days_left: number }

export function StaffFees() {
  const q = useQuery({ queryKey: ['staff-fees'], queryFn: () => api<{ items: FeeRow[]; total: number }>('/staff/fees'), refetchInterval: 8000 })
  const items = q.data?.items ?? []
  const late = items.filter((i) => i.days_left < 0).length
  return (
    <div>
      <PageHeader title="Unpaid fees" subtitle="Students with an open charge. To record a payment or send a reminder, ask the assistant." action={<AssistantLink to="/staff/assistant" className={buttonClass('accent')}>Ask the assistant</AssistantLink>} />
      {q.data && (
        <div className="mt-6 grid grid-cols-2 gap-3 md:grid-cols-3 md:gap-4">
          <StatCard tone={items.length > 0 ? 'primary' : 'plain'} label="Students who owe" value={String(items.length)} note="Open charges" />
          <StatCard label="Total open" value={thb(q.data.total)} note="All open charges together" />
          <StatCard label="Past the due date" value={String(late)} note={late > 0 ? 'Needs a reminder now' : 'None is late'} />
        </div>
      )}
      <div className="mt-6">
        {q.isError ? <ErrorState error={q.error} onRetry={() => void q.refetch()} /> : !q.data ? <LoadingBlock rows={4} label="Loading the unpaid fees" /> : items.length === 0 ? (
          <EmptyState title="All fees are paid">No student owes a fee.</EmptyState>
        ) : (
          <ResponsiveTable rows={items} rowKey={(i) => i.student_no} columns={[
            { header: 'Student', cell: (i) => <span className="text-foreground">{i.name}</span> },
            { header: 'Student ID', cell: (i) => i.student_no },
            { header: 'Charge', cell: (i) => <span className="text-muted-foreground">{i.description}</span> },
            { header: 'Amount', cell: (i) => thb(i.amount) },
            { header: 'Due', cell: (i) => <StatusPill tone={i.days_left < 0 ? 'destructive' : i.days_left <= 3 ? 'warning' : 'neutral'}>{i.days_left < 0 ? `Late, ${i.due}` : i.days_left === 0 ? 'Due today' : `Due ${i.due}`}</StatusPill> }]} />
        )}
      </div>
    </div>
  )
}

/* ---------- Library loans, for the Library ---------- */
interface LoanRow { id: number; title: string; student: string; student_no: string; due: string; due_short: string; days_left: number; state: 'overdue' | 'due soon' | 'on loan'; renewals: number }

export function StaffLoans() {
  const q = useQuery({ queryKey: ['staff-loans'], queryFn: () => api<{ items: LoanRow[] }>('/staff/loans'), refetchInterval: 8000 })
  const items = q.data?.items ?? []
  const count = (s: LoanRow['state']) => items.filter((i) => i.state === s).length
  return (
    <div>
      <PageHeader title="Library loans" subtitle="Every book on loan, with the oldest due date first." action={<AssistantLink to="/staff/assistant" className={buttonClass('accent')}>Ask the assistant</AssistantLink>} />
      {q.data && (
        <div className="mt-6 grid grid-cols-2 gap-3 md:grid-cols-3 md:gap-4">
          <StatCard tone={count('overdue') > 0 ? 'primary' : 'plain'} label="Overdue" value={String(count('overdue'))} note={count('overdue') > 0 ? 'Past the due date' : 'No loan is late'} />
          <StatCard label="Due in 7 days" value={String(count('due soon'))} note="Coming back soon" />
          <StatCard label="On loan" value={String(items.length)} note="All loans" />
        </div>
      )}
      <div className="mt-6">
        {q.isError ? <ErrorState error={q.error} onRetry={() => void q.refetch()} /> : !q.data ? <LoadingBlock rows={4} label="Loading the loans" /> : items.length === 0 ? (
          <EmptyState title="No book is on loan">Loans show here when a student borrows a book.</EmptyState>
        ) : (
          <ResponsiveTable rows={items} rowKey={(i) => i.id} columns={[
            { header: 'Book', cell: (i) => <span className="text-foreground">{i.title}</span> },
            { header: 'Student', cell: (i) => `${i.student}, ${i.student_no}` },
            { header: 'Due', cell: (i) => i.due },
            { header: 'State', cell: (i) => <StatusPill tone={i.state === 'overdue' ? 'destructive' : i.state === 'due soon' ? 'warning' : 'neutral'}>{i.state === 'overdue' ? `Overdue, ${-i.days_left} day${i.days_left === -1 ? '' : 's'}` : i.state === 'due soon' ? `Due in ${i.days_left} day${i.days_left === 1 ? '' : 's'}` : 'On loan'}</StatusPill> },
            { header: 'Renewals', cell: (i) => <span className="text-muted-foreground">{i.renewals} of 2</span> }]} />
        )}
      </div>
    </div>
  )
}

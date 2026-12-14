import type { User } from './types'

/** True when the unit of this staff account holds the right. A student holds none. */
export const can = (user: User | null | undefined, right: string) => !!user?.rights?.rights.includes(right)

/** The first page of an account that works in the staff area. An instructor has its own console. */
export function staffHome(user: User): string {
  if (user.role === 'instructor') return '/instructor'
  if (can(user, 'chats') || can(user, 'requests')) return '/staff/queue'
  if (can(user, 'payments')) return '/staff/fees'
  if (can(user, 'library')) return '/staff/loans'
  return '/staff/assistant'
}

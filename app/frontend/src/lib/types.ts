export type Role = 'student' | 'staff' | 'instructor'

/** What the unit of a staff account may do. The server sends it with the account. */
export interface StaffRights {
  unit: string | null
  rights: string[]
  can_read: string[]
  can_change: string[]
  cannot: string[]
}

export interface User {
  id: string
  name: string
  role: Role
  initials: string
  username: string
  email: string
  student_no: string | null
  program: string | null
  year: number | null
  unit: string | null
  rights: StaffRights | null
}

export interface Booking {
  id: number
  reference: string
  room: string
  place: string
  date: string
  weekday: string
  year: number
  channel: string
  start: string
  end: string
  time: string
  people: number
  status: 'confirmed' | 'cancelled' | 'completed'
  start_at: string
  when: string
  access_code: string
  booked_at: string
}

export interface RoomDay {
  days: { date: string; label: string }[]
  date: string
  rooms: { id: string; name: string; place: string; capacity: number; slots: { slot_id: number; start: string; end: string; state: 'free' | 'booked' | 'mine' | 'past' | 'clash' }[] }[]
}

export interface RequestItem {
  id: string
  type: string
  submitted: string
  status: string
  status_label: string
}

export interface Stat {
  title: string
  note: string
}

export interface Dashboard {
  name: string
  today: string
  greeting: string
  balance: { amount: number; note: string }
  open_requests: { count: number; note: string }
  next_booking: Stat
  next_class: Stat
  gpa: Stat
  loans: Stat
  requests: RequestItem[]
  bookings: Booking[]
}

export interface ClassItem {
  weekday: number
  day: string
  start: string
  end: string
  code: string
  title: string
  room: string
  teacher: string
}

export interface Studies {
  semester: string
  today: number
  timetable: ClassItem[]
  attendance: { code: string; title: string; present: number; held: number; percent: number; status: 'ok' | 'limit' | 'below'; status_text: string }[]
  next: (ClassItem & { when: string }) | null
  gpa: number | null
  credits: number
  required: number
  semesters: { name: string; gpa: number; courses: { code: string; title: string; grade: string; credits: number }[] }[]
}

export interface Loan {
  id: number
  title: string
  author: string
  due: string
  renewals_left: number
  refusal: string | null
}

export interface Library {
  loans: Loan[]
  books: { id: number; title: string; author: string; subject: string; available: number; copies: number }[]
}

export interface Fees {
  balance: number
  slip_under_review: boolean
  items: { id: number; description: string; amount: number; due: string; status: 'open' | 'paid'; paid_on: string | null }[]
}

export interface NotificationItem {
  id: number
  title: string
  body: string
  at: string
  when: string
  read: boolean
  link: string
}

export interface TraceStep {
  agent: string
  text: string
}

export interface ChatMessage {
  id: number
  sender: 'user' | 'assistant' | 'staff' | 'system'
  sender_name: string | null
  body: string
  at: string
  time: string
  day: string
  file: { id: number; name: string; mime: string } | null
  trace: TraceStep[] | null
  mode: string | null
  pending: boolean
  kind: string | null
  source?: string | null
  channel?: string
}

export interface ConversationState {
  owner: 'assistant' | 'waiting' | 'staff'
  staff_name: string | null
  staff_unit: string | null
  reason: string | null
}

export interface Thread {
  conversation: ConversationState
  messages: ChatMessage[]
  mode: string
  live: boolean
}

export interface StaffConversationRow {
  id: number
  student: string
  student_no: string
  initials: string
  owner: 'waiting' | 'staff'
  reason: string | null
  handed_at: string | null
  ago: string
  preview: string
  channel: string
}

export interface StaffConversation {
  id: number
  owner: 'assistant' | 'waiting' | 'staff'
  owner_name: string | null
  mine: boolean
  student: { name: string; student_no: string; program: string; year: number; initials: string }
  channel: string
  reason: string | null
  handed_at: string | null
  messages: ChatMessage[]
  fees: { open: { charge_id: number; description: string; amount: number; due: string } | null; last_paid: { amount: number; on: string } | null }
}

export interface QueueItem {
  kind: 'chat' | 'request'
  id: number | string
  title: string
  state: string
  ago: string
  at: string
}

export interface AuditItem {
  id: number
  at: string
  time: string
  actor: string
  action: string
  target: string
  detail: string
}

export interface RequestDetail {
  id: string
  type: string
  status: string
  status_label: string
  copies: number
  delivery: string
  fee: string
  channel: string
  submitted_at: string
  steps: { status: string; label: string; at: string | null }[]
}

export interface StaffRequest extends RequestDetail {
  student: string
  student_no: string
  next_action: string | null
}

export interface Handbook {
  title: string
  sections: { number: string; chapter: string; title: string; text: string }[]
}

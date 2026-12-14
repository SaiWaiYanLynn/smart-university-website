import { lazy, Suspense, useEffect } from 'react'
import { Navigate, Outlet, Route, Routes, useLocation } from 'react-router-dom'
import { AssistantPopup } from './components/AssistantPopup'
import { StudentShell } from './components/AppShell'
import { StaffShell } from './components/StaffShell'
import { BackLink } from './components/ui'
import { useAuth } from './lib/auth'
import { can, staffHome } from './lib/rights'
import type { Role } from './lib/types'
import Assistant from './pages/Assistant'
import Dashboard from './pages/Dashboard'
import Home from './pages/Home'
import Login, { homeFor } from './pages/Login'
import NotFound from './pages/NotFound'
import { AuditLog, ConversationDetail, Conversations, Queue, StaffAssistant } from './pages/StaffPages'

// Doherty threshold and a small first download: only the pages a visitor lands on first load at once. The rest load when the visitor opens them.
const BookingDetail = lazy(() => import('./pages/BookingDetail'))
const Bookings = lazy(() => import('./pages/Bookings'))
const Fees = lazy(() => import('./pages/Fees'))
const Handbook = lazy(() => import('./pages/Handbook'))
const Library = lazy(() => import('./pages/Library'))
const Admissions = lazy(() => import('./pages/Admissions'))
const Calendar = lazy(() => import('./pages/Calendar'))
const Campus = lazy(() => import('./pages/Campus'))
const Contact = lazy(() => import('./pages/Contact'))
const Programs = lazy(() => import('./pages/Programs'))
const NewBooking = lazy(() => import('./pages/NewBooking'))
const Profile = lazy(() => import('./pages/Profile'))
const RequestDetail = lazy(() => import('./pages/RequestDetail'))
const Requests = lazy(() => import('./pages/Requests'))
const InstructorHome = lazy(() => import('./pages/InstructorPages').then((m) => ({ default: m.InstructorHome })))
const InstructorClass = lazy(() => import('./pages/InstructorPages').then((m) => ({ default: m.InstructorClass })))
const InstructorAdvisees = lazy(() => import('./pages/InstructorPages').then((m) => ({ default: m.InstructorAdvisees })))
const StaffFees = lazy(() => import('./pages/StaffUnits').then((m) => ({ default: m.StaffFees })))
const StaffLoans = lazy(() => import('./pages/StaffUnits').then((m) => ({ default: m.StaffLoans })))
const StaffRequest = lazy(() => import('./pages/StaffRequest'))
const Studies = lazy(() => import('./pages/Studies'))
const Notifications = lazy(() => import('./pages/Notifications'))
const NewsList = lazy(() => import('./pages/News').then((m) => ({ default: m.NewsList })))
const NewsArticle = lazy(() => import('./pages/News').then((m) => ({ default: m.NewsArticle })))

function PortalLayout() {
  const { user, loading } = useAuth()
  if (loading) return <p role="status" className="p-8 text-body-14 text-muted-foreground">Loading</p>
  if (user?.role === 'student') return (
    <AssistantPopup key={user.role} fullPage="/assistant" assistant={<Assistant compact />}><StudentShell /></AssistantPopup>
  )
  if (user?.role === 'staff') return (
    <AssistantPopup key={user.role} fullPage="/staff/assistant" assistant={<StaffAssistant compact />}><StaffShell /></AssistantPopup>
  )
  if (user?.role === 'instructor') return (
    <AssistantPopup key={user.role} fullPage="/instructor/assistant" assistant={<StaffAssistant compact />}><StaffShell /></AssistantPopup>
  )
  return <Outlet />
}

function Protected({ role }: { role: Role }) {
  const { user } = useAuth()
  if (!user) return <Navigate to="/login" replace />
  if (user.role !== role) return <Navigate to={homeFor(user)} replace />
  return <Outlet />
}

/** A staff page that only the units with one of these rights may open. Another unit goes to its own first page. */
function RequireRight({ any }: { any: string[] }) {
  const { user } = useAuth()
  if (!user) return <Navigate to="/login" replace />
  if (!any.some((r) => can(user, r))) return <Navigate to={staffHome(user)} replace />
  return <Outlet />
}

function StaffIndex() {
  const { user } = useAuth()
  return <Navigate to={user ? staffHome(user) : '/login'} replace />
}

function DetailLayout({ to, label }: { to: string; label: string }) {
  return (
    <>
      <div className="-ml-2 mb-2 w-fit"><BackLink to={to}>{label}</BackLink></div>
      <Outlet />
    </>
  )
}

function StaffConversationLayout() {
  const { state } = useLocation()
  return state?.fromQueue === true
    ? <DetailLayout to="/staff/queue" label="Back to queue" />
    : <DetailLayout to="/staff/conversations" label="Back to conversations" />
}

function Start() {
  const { user, loading } = useAuth()
  if (loading) return null
  return user ? <Navigate to={homeFor(user)} replace /> : <Home />
}

// One title for every page, so the browser tab and the history say where the user is.
const TITLES: [RegExp, string][] = [
  [/^\/login/, 'Log in'], [/^\/programs/, 'Programs'], [/^\/news/, 'News'], [/^\/campus/, 'Campus'], [/^\/admissions/, 'Admissions'], [/^\/calendar/, 'Academic calendar'], [/^\/contact/, 'Contact'], [/^\/handbook/, 'Student Handbook'],
  [/^\/dashboard/, 'Dashboard'], [/^\/assistant/, 'Assistant'], [/^\/studies/, 'Studies'], [/^\/library/, 'Library'], [/^\/fees/, 'Fees'],
  [/^\/requests\/.+/, 'Request'], [/^\/requests/, 'My requests'], [/^\/bookings\/new/, 'Book a study room'], [/^\/bookings\/.+/, 'Booking'], [/^\/bookings/, 'My bookings'],
  [/^\/notifications/, 'Notifications'], [/^\/profile/, 'Profile'],
  [/^\/instructor\/classes/, 'Class'], [/^\/instructor\/advisees/, 'My advisees'], [/^\/instructor\/assistant/, 'Assistant'], [/^\/instructor\/profile/, 'Profile'], [/^\/instructor/, 'My classes'],
  [/^\/staff\/queue/, 'Queue'], [/^\/staff\/conversations/, 'Conversations'], [/^\/staff\/assistant/, 'Assistant'], [/^\/staff\/audit/, 'Audit log'], [/^\/staff\/requests/, 'Request'], [/^\/staff\/profile/, 'Profile'],
]
function TitleSync() {
  const { pathname, hash } = useLocation()
  // A new page starts at the top. A link with a hash, such as a handbook section, scrolls to that place instead.
  useEffect(() => { if (!hash) window.scrollTo(0, 0) }, [pathname, hash])
  useEffect(() => {
    const page = TITLES.find(([re]) => re.test(pathname))?.[1]
    const area = pathname.startsWith('/staff') ? 'Staff console, ' : pathname.startsWith('/instructor') ? 'Instructor console, ' : ''
    document.title = page ? `${page} | ${area}Thales University` : 'Thales University'
  }, [pathname])
  return null
}

export default function App() {
  return (
    <>
    <TitleSync />
    <Suspense fallback={<p role="status" className="p-8 text-body-14 text-muted-foreground">Loading</p>}>
    <Routes>
      <Route path="/" element={<Start />} />
      <Route path="/login" element={<Login />} />
      <Route path="/programs" element={<Programs />} />
      <Route path="/news" element={<NewsList />} />
      <Route path="/news/:slug" element={<NewsArticle />} />
      <Route path="/campus" element={<Campus />} />
      <Route path="/admissions" element={<Admissions />} />
      <Route path="/calendar" element={<Calendar />} />
      <Route path="/contact" element={<Contact />} />
      <Route element={<PortalLayout />}>
        <Route path="/handbook" element={<Handbook />} />
        <Route element={<Protected role="student" />}>
          <Route path="/dashboard" element={<Dashboard />} />
          <Route path="/assistant" element={<Assistant />} />
          <Route path="/studies" element={<Studies />} />
          <Route path="/library" element={<Library />} />
          <Route path="/fees" element={<Fees />} />
          <Route path="/requests" element={<Requests />} />
          <Route element={<DetailLayout to="/requests" label="Back to my requests" />}>
            <Route path="/requests/:id" element={<RequestDetail />} />
          </Route>
          <Route path="/bookings" element={<Bookings />} />
          <Route element={<DetailLayout to="/bookings" label="Back to my bookings" />}>
            <Route path="/bookings/new" element={<NewBooking />} />
            <Route path="/bookings/:id" element={<BookingDetail />} />
          </Route>
          <Route path="/notifications" element={<Notifications />} />
          <Route path="/profile" element={<Profile />} />
        </Route>
        <Route path="/instructor" element={<Protected role="instructor" />}>
          <Route index element={<InstructorHome />} />
          <Route element={<DetailLayout to="/instructor" label="Back to my classes" />}>
            <Route path="classes/:code" element={<InstructorClass />} />
          </Route>
          <Route path="advisees" element={<InstructorAdvisees />} />
          <Route path="assistant" element={<StaffAssistant />} />
          <Route path="profile" element={<Profile />} />
        </Route>
        <Route path="/staff" element={<Protected role="staff" />}>
          <Route index element={<StaffIndex />} />
          <Route element={<RequireRight any={['chats', 'requests']} />}>
            <Route path="queue" element={<Queue />} />
          </Route>
          <Route element={<RequireRight any={['chats']} />}>
            <Route path="conversations" element={<Conversations />} />
            <Route element={<StaffConversationLayout />}>
              <Route path="conversations/:id" element={<ConversationDetail />} />
            </Route>
          </Route>
          <Route element={<RequireRight any={['payments']} />}>
            <Route path="fees" element={<StaffFees />} />
          </Route>
          <Route element={<RequireRight any={['library']} />}>
            <Route path="loans" element={<StaffLoans />} />
          </Route>
          <Route path="assistant" element={<StaffAssistant />} />
          <Route path="audit" element={<AuditLog />} />
          <Route path="profile" element={<Profile />} />
          <Route element={<RequireRight any={['requests']} />}>
            <Route element={<DetailLayout to="/staff/queue" label="Back to queue" />}>
              <Route path="requests/:id" element={<StaffRequest />} />
            </Route>
          </Route>
        </Route>
      </Route>
      <Route path="*" element={<NotFound />} />
    </Routes>
    </Suspense>
    </>
  )
}

import { Navigate, Outlet, Route, Routes, useLocation } from 'react-router-dom'
import { AssistantPopup } from './components/AssistantPopup'
import { StudentShell } from './components/AppShell'
import { StaffShell } from './components/StaffShell'
import { BackLink } from './components/ui'
import { useAuth } from './lib/auth'
import type { Role } from './lib/types'
import Assistant from './pages/Assistant'
import BookingDetail from './pages/BookingDetail'
import Bookings from './pages/Bookings'
import Dashboard from './pages/Dashboard'
import Fees from './pages/Fees'
import Handbook from './pages/Handbook'
import Home from './pages/Home'
import Library from './pages/Library'
import Campus from './pages/Campus'
import Login, { homeFor } from './pages/Login'
import { NewsArticle, NewsList } from './pages/News'
import Programs from './pages/Programs'
import NewBooking from './pages/NewBooking'
import NotFound from './pages/NotFound'
import Notifications from './pages/Notifications'
import Profile from './pages/Profile'
import RequestDetail from './pages/RequestDetail'
import Requests from './pages/Requests'
import StaffRequest from './pages/StaffRequest'
import Studies from './pages/Studies'
import { AuditLog, ConversationDetail, Conversations, Queue, StaffAssistant } from './pages/StaffPages'

function PortalLayout() {
  const { user, loading } = useAuth()
  if (loading) return <p role="status" className="p-8 text-body-14 text-muted-foreground">Loading</p>
  if (user?.role === 'student') return (
    <AssistantPopup key={user.role} fullPage="/assistant" assistant={<Assistant compact />}><StudentShell /></AssistantPopup>
  )
  if (user?.role === 'staff') return (
    <AssistantPopup key={user.role} fullPage="/staff/assistant" assistant={<StaffAssistant compact />}><StaffShell /></AssistantPopup>
  )
  return <Outlet />
}

function Protected({ role }: { role: Role }) {
  const { user } = useAuth()
  if (!user) return <Navigate to="/login" replace />
  if (user.role !== role) return <Navigate to={homeFor(user)} replace />
  return <Outlet />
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

export default function App() {
  return (
    <Routes>
      <Route path="/" element={<Start />} />
      <Route path="/login" element={<Login />} />
      <Route path="/programs" element={<Programs />} />
      <Route path="/news" element={<NewsList />} />
      <Route path="/news/:slug" element={<NewsArticle />} />
      <Route path="/campus" element={<Campus />} />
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
        <Route path="/staff" element={<Protected role="staff" />}>
          <Route index element={<Navigate to="queue" replace />} />
          <Route path="queue" element={<Queue />} />
          <Route path="conversations" element={<Conversations />} />
          <Route element={<StaffConversationLayout />}>
            <Route path="conversations/:id" element={<ConversationDetail />} />
          </Route>
          <Route path="assistant" element={<StaffAssistant />} />
          <Route path="audit" element={<AuditLog />} />
          <Route path="profile" element={<Profile />} />
          <Route element={<DetailLayout to="/staff/queue" label="Back to queue" />}>
            <Route path="requests/:id" element={<StaffRequest />} />
          </Route>
        </Route>
      </Route>
      <Route path="*" element={<NotFound />} />
    </Routes>
  )
}

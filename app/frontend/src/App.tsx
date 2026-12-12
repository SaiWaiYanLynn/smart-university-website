import { Navigate, Route, Routes } from 'react-router-dom'
import { StudentShell } from './components/AppShell'
import { StaffShell } from './components/StaffShell'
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
import Login, { homeFor } from './pages/Login'
import NewBooking from './pages/NewBooking'
import NotFound from './pages/NotFound'
import Profile from './pages/Profile'
import Notifications from './pages/Notifications'
import RequestDetail from './pages/RequestDetail'
import Requests from './pages/Requests'
import StaffRequest from './pages/StaffRequest'
import Studies from './pages/Studies'
import { AuditLog, ConversationDetail, Conversations, Queue, StaffAssistant } from './pages/StaffPages'

function Protected({ role, children }: { role: Role; children: React.ReactNode }) {
  const { user, loading } = useAuth()
  if (loading) return <p role="status" className="p-8 text-body-14 text-muted-foreground">Loading</p>
  if (!user) return <Navigate to="/login" replace />
  if (user.role !== role) return <Navigate to={homeFor(user)} replace />
  return <>{children}</>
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
      <Route path="/handbook" element={<Handbook />} />
      <Route element={<Protected role="student"><StudentShell /></Protected>}>
        <Route path="/dashboard" element={<Dashboard />} />
        <Route path="/assistant" element={<Assistant />} />
        <Route path="/studies" element={<Studies />} />
        <Route path="/library" element={<Library />} />
        <Route path="/fees" element={<Fees />} />
        <Route path="/requests" element={<Requests />} />
        <Route path="/requests/:id" element={<RequestDetail />} />
        <Route path="/bookings" element={<Bookings />} />
        <Route path="/bookings/new" element={<NewBooking />} />
        <Route path="/bookings/:id" element={<BookingDetail />} />
        <Route path="/notifications" element={<Notifications />} />
        <Route path="/profile" element={<Profile />} />
      </Route>
      <Route path="/staff" element={<Protected role="staff"><StaffShell /></Protected>}>
        <Route index element={<Navigate to="queue" replace />} />
        <Route path="queue" element={<Queue />} />
        <Route path="conversations" element={<Conversations />} />
        <Route path="conversations/:id" element={<ConversationDetail />} />
        <Route path="assistant" element={<StaffAssistant />} />
        <Route path="audit" element={<AuditLog />} />
        <Route path="profile" element={<Profile />} />
        <Route path="requests/:id" element={<StaffRequest />} />
      </Route>
      <Route path="*" element={<NotFound />} />
    </Routes>
  )
}

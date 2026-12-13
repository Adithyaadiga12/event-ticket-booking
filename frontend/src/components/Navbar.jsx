import { NavLink } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'

const linkClass = ({ isActive }) =>
  `rounded-lg px-3 py-1.5 text-sm font-medium ${isActive ? 'bg-indigo-50 text-indigo-700' : 'text-slate-600 hover:text-slate-900'}`

export default function Navbar() {
  const { user, logout } = useAuth()
  return (
    <header className="sticky top-0 z-10 border-b border-slate-200 bg-white/90 backdrop-blur">
      <nav className="mx-auto flex max-w-6xl flex-wrap items-center gap-2 px-4 py-3">
        <span className="mr-auto text-lg font-extrabold tracking-tight text-indigo-600">🎟 TicketHub</span>
        <NavLink to="/" end className={linkClass}>Events</NavLink>
        <NavLink to="/bookings" className={linkClass}>My Bookings</NavLink>
        {user.is_admin && <NavLink to="/admin" className={linkClass}>Admin</NavLink>}
        <span className="hidden text-sm text-slate-400 sm:inline">{user.email}</span>
        <button className="btn-secondary !py-1.5" onClick={logout}>Log out</button>
      </nav>
    </header>
  )
}

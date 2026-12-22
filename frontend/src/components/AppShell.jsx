import { useEffect, useState } from 'react'
import { Link, NavLink, Outlet, useNavigate } from 'react-router-dom'
import {
  Bell,
  LayoutDashboard,
  ScanLine,
  History,
  QrCode,
  FileText,
  Settings,
  ShieldCheck,
  Menu,
  LogOut,
} from 'lucide-react'
import { clearSession, getStoredUser } from '../auth'
import { applyAppPreferences } from '../preferences'
import Brand from './Brand'

const links = [
  { to: '/dashboard', label: 'Overview', icon: LayoutDashboard },
  { to: '/scan', label: 'URL Scanner', icon: ScanLine },
  { to: '/history', label: 'Scan History', icon: History },
  { to: '/qr', label: 'QR Scanner', icon: QrCode },
  { to: '/reports', label: 'Reports', icon: FileText },
  { to: '/settings', label: 'Settings', icon: Settings },
]

export default function AppShell() {
  const [open, setOpen] = useState(false)
  const navigate = useNavigate()
  const [user, setUser] = useState(getStoredUser)

  useEffect(() => {
    const refreshUser = () => {
      const currentUser = getStoredUser()
      setUser(currentUser)
      applyAppPreferences(currentUser)
    }

    refreshUser()
    window.addEventListener('phishguard:user-updated', refreshUser)
    window.addEventListener('phishguard:settings-updated', refreshUser)
    return () => {
      window.removeEventListener('phishguard:user-updated', refreshUser)
      window.removeEventListener('phishguard:settings-updated', refreshUser)
    }
  }, [])

  const logout = () => {
    clearSession()
    navigate('/login')
  }

  return (
    <div className="app-shell">
      <aside className={`sidebar ${open ? 'sidebar--open' : ''}`}>
        <Brand compact />
        <nav className="sidebar-nav" aria-label="Primary navigation">
          {links.map(({ to, label, icon: Icon }) => (
            <NavLink
              key={to}
              to={to}
              onClick={() => setOpen(false)}
              className={({ isActive }) => `nav-item ${isActive ? 'nav-item--active' : ''}`}
            >
              <Icon size={18} />
              <span>{label}</span>
            </NavLink>
          ))}
        </nav>
        <div className="sidebar-security">
          <ShieldCheck size={18} />
          <div>
            <span>Security status</span>
            <strong>Protected</strong>
          </div>
        </div>
      </aside>

      {open && <button className="sidebar-backdrop" aria-label="Close menu" onClick={() => setOpen(false)} />}

      <section className="workspace">
        <header className="topbar">
          <button className="icon-button menu-button" onClick={() => setOpen(true)} aria-label="Open menu">
            <Menu size={20} />
          </button>
          <div className="topbar-status">
            <span className="status-dot" />
            Systems operational
          </div>
          <div className="topbar-actions">
            <Link
              to="/settings#notifications"
              className="icon-button"
              aria-label="Manage notification settings"
              title="Manage notification settings"
            >
              <Bell size={18} />
            </Link>
            <Link
              to="/settings"
              className="avatar"
              aria-label={`Open profile settings for ${user?.name || 'your account'}`}
              title={user?.email || 'Profile and settings'}
            >
              {(user?.name || 'P')[0].toUpperCase()}
            </Link>
            <button className="icon-button" onClick={logout} aria-label="Logout"><LogOut size={18} /></button>
          </div>
        </header>
        <main className="workspace-content">
          <Outlet />
        </main>
      </section>
    </div>
  )
}

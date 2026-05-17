// Tamas Lippenyi
// 2026-05-17
// lippi@lippi.hu
//
// Main application shell: sidebar navigation + top bar + content area.
// Used by all authenticated pages via React Router's nested route layout.

import { NavLink, Outlet, useNavigate } from 'react-router-dom'
import {
  LayoutDashboard, Library, Search, History,
  Settings, LogOut, Film
} from 'lucide-react'
import { authApi } from '@/api/auth'
import { cn } from '@/lib/utils'

const navItems = [
  { to: '/dashboard', icon: LayoutDashboard, label: 'Dashboard' },
  { to: '/libraries', icon: Library, label: 'Libraries' },
  { to: '/candidates', icon: Search, label: 'Candidates' },
  { to: '/runs', icon: History, label: 'Run History' },
  { to: '/settings', icon: Settings, label: 'Settings' },
]

export default function Layout() {
  const navigate = useNavigate()

  const handleLogout = async () => {
    await authApi.logout()
    navigate('/login')
  }

  return (
    <div className="flex h-screen overflow-hidden">
      {/* Sidebar */}
      <aside className="w-56 flex-shrink-0 bg-gray-900 border-r border-gray-800 flex flex-col">
        {/* Logo */}
        <div className="flex items-center gap-2 px-4 py-5 border-b border-gray-800">
          <Film className="text-plex" size={22} />
          <span className="font-semibold text-sm text-gray-100 leading-tight">
            Plex Retention<br />
            <span className="text-gray-400 font-normal">Manager</span>
          </span>
        </div>

        {/* Navigation */}
        <nav className="flex-1 overflow-y-auto px-2 py-4 space-y-1">
          {navItems.map(({ to, icon: Icon, label }) => (
            <NavLink
              key={to}
              to={to}
              className={({ isActive }) =>
                cn(
                  'flex items-center gap-3 px-3 py-2 rounded-md text-sm transition-colors',
                  isActive
                    ? 'bg-plex/10 text-plex'
                    : 'text-gray-400 hover:text-gray-100 hover:bg-gray-800'
                )
              }
            >
              <Icon size={16} />
              {label}
            </NavLink>
          ))}
        </nav>

        {/* Logout */}
        <div className="px-2 py-4 border-t border-gray-800">
          <button
            onClick={handleLogout}
            className="flex w-full items-center gap-3 px-3 py-2 rounded-md text-sm
                       text-gray-400 hover:text-gray-100 hover:bg-gray-800 transition-colors"
          >
            <LogOut size={16} />
            Logout
          </button>
        </div>
      </aside>

      {/* Main content */}
      <main className="flex-1 overflow-y-auto bg-gray-950">
        <div className="max-w-7xl mx-auto px-6 py-8">
          <Outlet />
        </div>
      </main>
    </div>
  )
}

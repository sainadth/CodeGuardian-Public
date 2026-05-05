import React, { useState, useEffect } from 'react'
import { BrowserRouter as Router, Routes, Route, Link, useLocation, useNavigate } from 'react-router-dom'
import { Search, LayoutList, Sparkles, User, LogOut, LogIn, BookMarked, Sun, Moon, Monitor } from 'lucide-react'
import Logo from './components/Logo'
import HomePage from './pages/HomePage'
import AnalyzePage from './pages/AnalyzePage'
import ResultsPage from './pages/ResultsPage'
import JobsPage from './pages/JobsPage'
import LoginPage from './pages/LoginPage'
import RegisterPage from './pages/RegisterPage'
import ProfilePage from './pages/ProfilePage'
import WatchlistPage from './pages/WatchlistPage'
import ErrorBoundary from './components/ErrorBoundary'
import ProtectedRoute from './components/ProtectedRoute'
import { AuthProvider, useAuth } from './contexts/AuthContext'
import './App.css'

/* ── Theme switcher ─────────────────────────────────────────── */
const THEME_CYCLE = { system: 'light', light: 'dark', dark: 'system' }
const THEME_ICONS = { light: Sun, dark: Moon, system: Monitor }
const THEME_LABELS = { light: 'Light', dark: 'Dark', system: 'System' }

function ThemeSwitcher() {
  const [mode, setMode] = useState(() => localStorage.getItem('cg-theme') || 'system')

  useEffect(() => {
    function applyTheme(m) {
      const prefersDark = window.matchMedia('(prefers-color-scheme: dark)').matches
      const isDark = m === 'dark' || (m === 'system' && prefersDark)
      document.documentElement.setAttribute('data-theme', isDark ? 'dark' : 'light')
    }
    applyTheme(mode)
    localStorage.setItem('cg-theme', mode)
    if (mode === 'system') {
      const mq = window.matchMedia('(prefers-color-scheme: dark)')
      const handler = () => applyTheme('system')
      mq.addEventListener('change', handler)
      return () => mq.removeEventListener('change', handler)
    }
  }, [mode])

  const Icon = THEME_ICONS[mode]
  return (
    <button
      className="theme-switcher"
      onClick={() => setMode(m => THEME_CYCLE[m] || 'system')}
      title={`Theme: ${THEME_LABELS[mode]} — click to cycle`}
      aria-label={`Current theme: ${THEME_LABELS[mode]}. Click to switch.`}
    >
      <Icon size={17} />
    </button>
  )
}

function NavLink({ to, icon: Icon, children }) {
  const location = useLocation()
  const isActive = location.pathname === to
  return (
    <Link to={to} className={`nav-link ${isActive ? 'nav-active' : ''}`}>
      <Icon size={17} />
      {children}
    </Link>
  )
}

function UserMenu() {
  const { user, logout } = useAuth()
  const navigate = useNavigate()
  const [open, setOpen] = useState(false)

  if (!user) {
    return (
      <Link to="/login" className="nav-link">
        <LogIn size={17} />
        Sign In
      </Link>
    )
  }

  const handleLogout = async () => {
    await logout()
    navigate('/')
    setOpen(false)
  }

  return (
    <div className="user-menu" style={{ position: 'relative' }}>
      <button
        className="nav-link user-menu-btn"
        onClick={() => setOpen(o => !o)}
        style={{ background: 'none', border: 'none', cursor: 'pointer' }}
      >
        <User size={17} />
        {user.username}
      </button>

      {open && (
        <div className="user-dropdown">
          <Link to="/profile" className="dropdown-item" onClick={() => setOpen(false)}>
            <User size={15} /> Profile
          </Link>
          <button className="dropdown-item dropdown-item-danger" onClick={handleLogout}>
            <LogOut size={15} /> Sign Out
          </button>
        </div>
      )}
    </div>
  )
}

function AppContent() {
  return (
    <div className="app">
      <nav className="navbar">
        <div className="nav-container">
          <Link to="/" className="nav-brand">
            <Logo size="nav" />
            <span>CodeGuardian</span>
          </Link>
          <div className="nav-links">
            <NavLink to="/" icon={Sparkles}>Home</NavLink>
            <NavLink to="/analyze" icon={Search}>Analyze</NavLink>
            <NavLink to="/jobs" icon={LayoutList}>Jobs</NavLink>
            <NavLink to="/watchlist" icon={BookMarked}>Watchlist</NavLink>
            <ThemeSwitcher />
            <UserMenu />
          </div>
        </div>
      </nav>

      <main className="main-content">
        <ErrorBoundary>
          <Routes>
            <Route path="/" element={<HomePage />} />
            <Route path="/analyze" element={<AnalyzePage />} />
            <Route path="/results/:jobId" element={<ResultsPage />} />
            <Route path="/jobs" element={<JobsPage />} />
            <Route path="/login" element={<LoginPage />} />
            <Route path="/register" element={<RegisterPage />} />
            <Route path="/profile" element={
              <ProtectedRoute><ProfilePage /></ProtectedRoute>
            } />
            <Route path="/watchlist" element={
              <ProtectedRoute><WatchlistPage /></ProtectedRoute>
            } />
          </Routes>
        </ErrorBoundary>
      </main>

      <footer className="footer">
        <p>&copy; {new Date().getFullYear()} CodeGuardian — Multi-Agent AI Code Analysis | Nexus</p>
      </footer>
    </div>
  )
}

function App() {
  return (
    <Router future={{ v7_startTransition: true, v7_relativeSplatPath: true }}>
      <AuthProvider>
        <AppContent />
      </AuthProvider>
    </Router>
  )
}

export default App

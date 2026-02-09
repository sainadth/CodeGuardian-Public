import React, { useState, useEffect } from 'react'
import { BrowserRouter as Router, Routes, Route, Link, useLocation } from 'react-router-dom'
import { Shield, Github, Upload, Activity, FileCode, Search, LayoutList, Sparkles, Sun, Moon } from 'lucide-react'
import HomePage from './pages/HomePage'
import AnalyzePage from './pages/AnalyzePage'
import ResultsPage from './pages/ResultsPage'
import JobsPage from './pages/JobsPage'
import './App.css'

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

function AppContent() {
  const [theme, setTheme] = useState(() => {
    const stored = localStorage.getItem('theme')
    if (stored) return stored
    return window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light'
  })

  useEffect(() => {
    document.documentElement.setAttribute('data-theme', theme)
    localStorage.setItem('theme', theme)
  }, [theme])

  const toggleTheme = () => setTheme(prev => (prev === 'dark' ? 'light' : 'dark'))

  return (
    <div className="app">
      <nav className="navbar">
        <div className="nav-container">
          <Link to="/" className="nav-brand">
            <Shield size={26} />
            <span>CodeGuardian</span>
          </Link>
          <div className="nav-links">
            <NavLink to="/" icon={Sparkles}>Home</NavLink>
            <NavLink to="/analyze" icon={Search}>Analyze</NavLink>
            <NavLink to="/jobs" icon={LayoutList}>Jobs</NavLink>
            <button className="theme-toggle" onClick={toggleTheme} aria-label="Toggle dark mode">
              {theme === 'dark' ? <Sun size={18} /> : <Moon size={18} />}
            </button>
          </div>
        </div>
      </nav>

      <main className="main-content">
        <Routes>
          <Route path="/" element={<HomePage />} />
          <Route path="/analyze" element={<AnalyzePage />} />
          <Route path="/results/:jobId" element={<ResultsPage />} />
          <Route path="/jobs" element={<JobsPage />} />
        </Routes>
      </main>

      <footer className="footer">
        <p>© 2025 CodeGuardian — Multi-Agent AI Code Analysis | Nexus</p>
      </footer>
    </div>
  )
}

function App() {
  return (
    <Router>
      <AppContent />
    </Router>
  )
}

export default App

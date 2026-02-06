import React, { useState } from 'react'
import { BrowserRouter as Router, Routes, Route, Link } from 'react-router-dom'
import { Shield, Github, Upload, Activity, FileCode } from 'lucide-react'
import HomePage from './pages/HomePage'
import AnalyzePage from './pages/AnalyzePage'
import ResultsPage from './pages/ResultsPage'
import JobsPage from './pages/JobsPage'
import './App.css'

function App() {
  return (
    <Router>
      <div className="app">
        <nav className="navbar">
          <div className="nav-container">
            <Link to="/" className="nav-brand">
              <Shield size={28} />
              <span>CodeGuardian</span>
            </Link>
            <div className="nav-links">
              <Link to="/" className="nav-link">
                <FileCode size={18} />
                Home
              </Link>
              <Link to="/analyze" className="nav-link">
                <Activity size={18} />
                Analyze
              </Link>
              <Link to="/jobs" className="nav-link">
                <Github size={18} />
                Jobs
              </Link>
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
          <p>© 2026 CodeGuardian - Agent³ Team | Graduate Capstone Project</p>
        </footer>
      </div>
    </Router>
  )
}

export default App

import React from 'react'
import { useNavigate } from 'react-router-dom'
import { 
  Shield, Zap, Eye, Lock, TrendingUp, FileCode, 
  Code2, Search, Bug, Gauge, TestTube2, Sparkles,
  ChevronRight, Globe
} from 'lucide-react'

const LANGUAGES = [
  { name: 'Python', color: '#3572A5' },
  { name: 'JavaScript', color: '#f1e05a' },
  { name: 'TypeScript', color: '#3178c6' },
  { name: 'React/JSX', color: '#61dafb' },
  { name: 'Java', color: '#b07219' },
  { name: 'Go', color: '#00ADD8' },
  { name: 'Rust', color: '#dea584' },
  { name: 'C/C++', color: '#555555' },
  { name: 'C#', color: '#178600' },
  { name: 'Ruby', color: '#701516' },
  { name: 'PHP', color: '#4F5D95' },
  { name: 'Kotlin', color: '#A97BFF' },
  { name: 'Swift', color: '#F05138' },
  { name: 'Scala', color: '#c22d40' },
  { name: 'Shell', color: '#89e051' },
]

function HomePage() {
  const navigate = useNavigate()

  return (
    <div className="home-page">
      <div className="hero">
        <div className="hero-content">
          <h1 className="hero-title">
            <Shield size={48} className="hero-icon" />
            CodeGuardian
          </h1>
          <p className="hero-subtitle">
            Multi-Agent AI-Powered Code Review & Security Analysis
          </p>
          <p className="hero-description">
            Coordinates 4 specialist AI agents — Security, Quality, Performance & Coverage — 
            to deliver comprehensive analysis across 15+ programming languages.
          </p>
          <button className="btn btn-primary btn-lg" onClick={() => navigate('/analyze')}>
            <Sparkles size={20} />
            Start Analysis
            <ChevronRight size={18} />
          </button>
        </div>
      </div>

      <div className="features">
        <h2 className="section-title">Powered by Specialist AI Agents</h2>
        <div className="features-grid">
          <div className="feature-card">
            <div className="feature-icon security">
              <Shield size={28} />
            </div>
            <h3>Security Agent</h3>
            <p>Detects vulnerabilities, injection flaws, hardcoded secrets & insecure patterns using Bandit, Semgrep & built-in rules</p>
          </div>

          <div className="feature-card">
            <div className="feature-icon quality">
              <Eye size={28} />
            </div>
            <h3>Quality Agent</h3>
            <p>Analyzes code quality, style violations & maintainability using Pylint, ESLint & language-aware patterns</p>
          </div>

          <div className="feature-card">
            <div className="feature-icon performance">
              <Gauge size={28} />
            </div>
            <h3>Performance Agent</h3>
            <p>Identifies complexity hotspots, performance bottlenecks & optimization opportunities via Radon & pattern analysis</p>
          </div>

          <div className="feature-card">
            <div className="feature-icon coverage">
              <TestTube2 size={28} />
            </div>
            <h3>Coverage Agent</h3>
            <p>Evaluates test coverage, detects missing test files & suggests critical areas needing tests</p>
          </div>
        </div>
      </div>

      <div className="languages-section">
        <h2 className="section-title">
          <Globe size={28} style={{ verticalAlign: 'middle', marginRight: '0.5rem' }} />
          15+ Languages Supported
        </h2>
        <div className="languages-grid">
          {LANGUAGES.map(lang => (
            <span key={lang.name} className="lang-chip">
              <span className="lang-dot" style={{ background: lang.color }}></span>
              {lang.name}
            </span>
          ))}
        </div>
      </div>

      <div className="cta-section">
        <div className="card">
          <h2>Ready to Secure Your Code?</h2>
          <p>Paste a GitHub URL and get a full multi-agent analysis in seconds</p>
          <div className="cta-buttons">
            <button className="btn btn-primary" onClick={() => navigate('/analyze')}>
              <Zap size={20} />
              Analyze Repository
            </button>
          </div>
        </div>
      </div>
    </div>
  )
}

export default HomePage

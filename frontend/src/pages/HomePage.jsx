import React from 'react'
import { useNavigate } from 'react-router-dom'
import {
  Shield, Zap, Eye, Gauge, TestTube2, Sparkles,
  ChevronRight, Globe, GitBranch, FileSearch, BarChart3,
} from 'lucide-react'

const LANGUAGES = [
  { name: 'Python',     color: '#3572A5' },
  { name: 'JavaScript', color: '#f1e05a' },
  { name: 'TypeScript', color: '#3178c6' },
  { name: 'React/JSX',  color: '#61dafb' },
  { name: 'Java',       color: '#b07219' },
  { name: 'Go',         color: '#00ADD8' },
  { name: 'Rust',       color: '#dea584' },
  { name: 'C/C++',      color: '#555555' },
  { name: 'C#',         color: '#178600' },
  { name: 'Ruby',       color: '#701516' },
  { name: 'PHP',        color: '#4F5D95' },
  { name: 'Kotlin',     color: '#A97BFF' },
  { name: 'Swift',      color: '#F05138' },
  { name: 'Scala',      color: '#c22d40' },
  { name: 'Shell',      color: '#89e051' },
]

function HomePage() {
  const navigate = useNavigate()

  return (
    <div className="home-page">

      {/* ── Hero ─────────────────────────────────────────────── */}
      <div className="hero">
        {/* Floating background orbs */}
        <div className="hero-orb-1" />
        <div className="hero-orb-2" />

        <div className="hero-content">
          <div className="hero-badge">
            <Sparkles size={12} />
            Powered by Multi-Agent AI
          </div>

          <h1 className="hero-title">
            <Shield size={52} className="hero-icon" />
            <span>Code<span className="gradient-text">Guardian</span></span>
          </h1>

          <p className="hero-subtitle">
            AI-Powered Code Review &amp; Security Analysis
          </p>
          <p className="hero-description">
            4 specialist AI agents — Security, Quality, Performance &amp; Coverage — analyze your
            code in parallel, cross-validate findings, and deliver a ranked executive report.
          </p>

          <div className="hero-cta">
            <button className="btn btn-primary btn-lg" onClick={() => navigate('/analyze')}>
              <Zap size={20} />
              Analyze Repository
              <ChevronRight size={18} />
            </button>
            <button
              className="btn btn-ghost btn-lg btn-ghost-orange"
              onClick={() => navigate('/jobs')}
            >
              View Past Jobs
            </button>
          </div>

          {/* Stats row */}
          <div className="hero-stats">
            <div className="hero-stat">
              <span className="hero-stat-number">4</span>
              <span className="hero-stat-label">AI Agents</span>
            </div>
            <div className="hero-stat-divider" />
            <div className="hero-stat">
              <span className="hero-stat-number">15+</span>
              <span className="hero-stat-label">Languages</span>
            </div>
            <div className="hero-stat-divider" />
            <div className="hero-stat">
              <span className="hero-stat-number">Real-time</span>
              <span className="hero-stat-label">Pipeline</span>
            </div>
            <div className="hero-stat-divider" />
            <div className="hero-stat">
              <span className="hero-stat-number">A – F</span>
              <span className="hero-stat-label">Health Grade</span>
            </div>
          </div>
        </div>
      </div>

      {/* ── Specialist Agents ────────────────────────────────── */}
      <div className="features">
        <h2 className="section-title">Powered by Specialist AI Agents</h2>
        <div className="features-grid">
          <div className="feature-card">
            <div className="feature-icon security"><Shield size={28} /></div>
            <h3>Security Agent</h3>
            <p>Detects vulnerabilities, injection flaws, hardcoded secrets &amp; insecure patterns using Bandit, Semgrep &amp; built-in rules</p>
          </div>
          <div className="feature-card">
            <div className="feature-icon quality"><Eye size={28} /></div>
            <h3>Quality Agent</h3>
            <p>Analyzes code quality, style violations &amp; maintainability using Pylint, ESLint &amp; language-aware patterns</p>
          </div>
          <div className="feature-card">
            <div className="feature-icon performance"><Gauge size={28} /></div>
            <h3>Performance Agent</h3>
            <p>Identifies complexity hotspots, performance bottlenecks &amp; optimization opportunities via Radon &amp; pattern analysis</p>
          </div>
          <div className="feature-card">
            <div className="feature-icon coverage"><TestTube2 size={28} /></div>
            <h3>Coverage Agent</h3>
            <p>Evaluates test coverage, detects missing test files &amp; suggests critical areas needing tests</p>
          </div>
        </div>
      </div>

      {/* ── How it works ─────────────────────────────────────── */}
      <div className="how-it-works">
        <h2 className="section-title">How It Works</h2>
        <div className="steps-grid">
          <div className="step-card">
            <div className="step-number">1</div>
            <h3>Submit</h3>
            <p>Paste a GitHub URL or upload source files. CodeGuardian clones and fingerprints your repository in seconds.</p>
          </div>
          <div className="step-card">
            <div className="step-number">2</div>
            <h3>Analyze</h3>
            <p>4 specialist agents run in parallel. The Orchestrator cross-validates conflicts and ranks every finding by priority.</p>
          </div>
          <div className="step-card">
            <div className="step-number">3</div>
            <h3>Report</h3>
            <p>Receive an executive report with a health grade, top fixes, SARIF export, and a downloadable PDF.</p>
          </div>
        </div>
      </div>

      {/* ── Languages ────────────────────────────────────────── */}
      <div className="languages-section">
        <h2 className="section-title">
          <Globe size={26} />
          15+ Languages Supported
        </h2>
        <div className="languages-grid">
          {LANGUAGES.map(lang => (
            <span key={lang.name} className="lang-chip">
              <span className="lang-dot" style={{ background: lang.color }} />
              {lang.name}
            </span>
          ))}
        </div>
      </div>

      {/* ── CTA ──────────────────────────────────────────────── */}
      <div className="cta-section">
        <div className="card">
          <h2>Ready to Secure Your Code?</h2>
          <p>Paste a GitHub URL and get a full multi-agent analysis in seconds</p>
          <div className="cta-buttons">
            <button className="btn btn-primary btn-lg" onClick={() => navigate('/analyze')}>
              <Zap size={20} />
              Analyze Repository
            </button>
            <button
              className="btn btn-ghost btn-lg btn-ghost-orange"
              onClick={() => navigate('/watchlist')}
            >
              <GitBranch size={18} />
              Add to Watchlist
            </button>
          </div>
        </div>
      </div>

    </div>
  )
}

export default HomePage

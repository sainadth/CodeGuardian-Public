import React from 'react'
import { useNavigate } from 'react-router-dom'
import {
  Shield, Zap, Eye, Gauge, TestTube2, Sparkles,
  ChevronRight, Globe, GitBranch, BarChart3,
  Cpu, ShieldCheck, Star, ArrowRight,
} from 'lucide-react'
import Logo from '../components/Logo'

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

const SPECIALIST_AGENTS = [
  {
    icon: Shield,
    cls:  'security',
    name: 'Security Agent',
    desc: 'Detects vulnerabilities, injection flaws, hardcoded secrets & insecure patterns using Bandit, Semgrep & built-in rules.',
  },
  {
    icon: Eye,
    cls:  'quality',
    name: 'Quality Agent',
    desc: 'Analyzes code quality, style violations & maintainability using Pylint, ESLint & language-aware pattern detection.',
  },
  {
    icon: Gauge,
    cls:  'performance',
    name: 'Performance Agent',
    desc: 'Identifies complexity hotspots, bottlenecks & optimization opportunities via Radon, Big-O analysis & pattern rules.',
  },
  {
    icon: TestTube2,
    cls:  'coverage',
    name: 'Coverage Agent',
    desc: 'Evaluates test coverage, detects missing test files & surfaces critical paths lacking test protection.',
  },
]

const SYNTHESIS_AGENTS = [
  {
    icon:  Cpu,
    cls:   'orchestrate',
    name:  'Orchestrator',
    label: 'Deduplicate & Rank',
    desc:  'Cross-validates findings from all 4 specialist agents. Deduplicates near-duplicate issues, resolves conflicts via LLM debate, and assigns final priority scores.',
  },
  {
    icon:  ShieldCheck,
    cls:   'verify',
    name:  'Verification Agent',
    label: 'Classify & Confirm',
    desc:  'Classifies every ranked issue as Confirmed, Likely, Uncertain, or False Positive using heuristic passes and LLM verification for critical findings.',
  },
  {
    icon:  Star,
    cls:   'review',
    name:  'AI Review',
    label: 'Score & Summarise',
    desc:  'Produces the executive summary, health score (0–100), grade (A–F), top-fix list and hotspot files — weighted by verification confidence, false positives excluded.',
  },
]

function HomePage() {
  const navigate = useNavigate()

  return (
    <div className="home-page">

      {/* ── Hero ──────────────────────────────────────────── */}
      <div className="hero">
        <div className="hero-orb-1" />
        <div className="hero-orb-2" />

        <div className="hero-content">
          <div className="hero-badge">
            <Sparkles size={12} />
            7-Agent AI Pipeline
          </div>

          <h1 className="hero-title">
            <Logo size="hero" />
            <span>Code<span className="gradient-text">Guardian</span></span>
          </h1>

          <p className="hero-subtitle">AI-Powered Code Review &amp; Security Analysis</p>
          <p className="hero-description">
            4 specialist agents analyze your code in parallel. An Orchestrator cross-validates
            every finding, a Verification agent confirms accuracy, and an AI Review agent
            delivers a graded executive report — all in one automated pipeline.
          </p>

          <div className="hero-cta">
            <button className="btn btn-primary btn-lg" onClick={() => navigate('/analyze')}>
              <Zap size={20} />
              Analyze Repository
              <ChevronRight size={18} />
            </button>
            <button className="btn btn-ghost btn-lg btn-ghost-orange" onClick={() => navigate('/jobs')}>
              View Past Jobs
            </button>
          </div>

          <div className="hero-stats">
            <div className="hero-stat">
              <span className="hero-stat-number">7</span>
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

      {/* ── Specialist Agents ─────────────────────────────── */}
      <div className="features">
        <div className="section-phase-header">
          <span className="phase-badge phase-badge-analysis">Phase 2 · Parallel Analysis</span>
          <h2 className="section-title">Specialist AI Agents</h2>
          <p className="section-subtitle">All four run simultaneously — no waiting, no bottlenecks.</p>
        </div>
        <div className="features-grid">
          {SPECIALIST_AGENTS.map(({ icon: Icon, cls, name, desc }) => (
            <div key={cls} className="feature-card">
              <div className={`feature-icon ${cls}`}><Icon size={28} /></div>
              <h3>{name}</h3>
              <p>{desc}</p>
            </div>
          ))}
        </div>
      </div>

      {/* ── Pipeline connector ────────────────────────────── */}
      <div className="pipeline-connector">
        <div className="pipeline-connector-line" />
        <span className="pipeline-connector-label">
          <ArrowRight size={14} />
          findings passed to synthesis
        </span>
        <div className="pipeline-connector-line" />
      </div>

      {/* ── Synthesis Pipeline ────────────────────────────── */}
      <div className="features features-synthesis">
        <div className="section-phase-header">
          <span className="phase-badge phase-badge-synthesis">Phase 3 · Synthesis</span>
          <h2 className="section-title">Synthesis Pipeline</h2>
          <p className="section-subtitle">Three sequential agents refine, verify and grade every finding.</p>
        </div>
        <div className="synthesis-grid">
          {SYNTHESIS_AGENTS.map(({ icon: Icon, cls, name, label, desc }, i) => (
            <React.Fragment key={cls}>
              <div className={`feature-card synthesis-card synthesis-card-${cls}`}>
                <div className={`feature-icon ${cls}`}><Icon size={28} /></div>
                <div className="synthesis-label">{label}</div>
                <h3>{name}</h3>
                <p>{desc}</p>
              </div>
              {i < SYNTHESIS_AGENTS.length - 1 && (
                <div className="synthesis-arrow" aria-hidden="true">
                  <ArrowRight size={20} />
                </div>
              )}
            </React.Fragment>
          ))}
        </div>
      </div>

      {/* ── How it works ──────────────────────────────────── */}
      <div className="how-it-works">
        <h2 className="section-title">How It Works</h2>
        <div className="steps-grid">
          <div className="step-card">
            <div className="step-number">1</div>
            <h3>Submit</h3>
            <p>Paste a GitHub URL or upload source files. CodeGuardian clones, detects languages, and builds project context in seconds.</p>
          </div>
          <div className="step-card">
            <div className="step-number">2</div>
            <h3>Analyze &amp; Synthesize</h3>
            <p>4 specialist agents run in parallel, then the Orchestrator deduplicates findings, the Verification agent confirms accuracy, and the AI Review agent grades the result.</p>
          </div>
          <div className="step-card">
            <div className="step-number">3</div>
            <h3>Report</h3>
            <p>Receive a health score, grade A–F, top fixes, verification breakdown, SARIF export for CI/CD, and a downloadable PDF.</p>
          </div>
        </div>
      </div>

      {/* ── Languages ─────────────────────────────────────── */}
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

      {/* ── CTA ───────────────────────────────────────────── */}
      <div className="cta-section">
        <div className="card">
          <h2>Ready to Secure Your Code?</h2>
          <p>Paste a GitHub URL and get a full 7-agent analysis in seconds</p>
          <div className="cta-buttons">
            <button className="btn btn-primary btn-lg" onClick={() => navigate('/analyze')}>
              <Zap size={20} />
              Analyze Repository
            </button>
            <button className="btn btn-ghost btn-lg btn-ghost-orange" onClick={() => navigate('/watchlist')}>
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

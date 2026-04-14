import React, { useRef, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import {
  Zap, Eye, Gauge, TestTube2, Sparkles,
  ChevronRight, Globe, GitBranch,
  Cpu, ShieldCheck, Star, ArrowRight, Shield,
} from 'lucide-react'
import { motion, useMotionValue, animate, useInView } from 'framer-motion'
import {
  PAGE_TRANSITION, STAGGER_CONTAINER, STAGGER_ITEM,
  SLIDE_UP, FADE_IN, CARD_TAP, CARD_HOVER,
  SLIDE_LEFT, STAGGER_SLOW,
} from '../lib/motionVariants'

/* ── Static data ─────────────────────────────────────────────── */

const LANGS_ROW1 = [
  { name: 'Python',     color: '#3572A5' },
  { name: 'JavaScript', color: '#f1e05a' },
  { name: 'TypeScript', color: '#3178c6' },
  { name: 'React/JSX',  color: '#61dafb' },
  { name: 'Java',       color: '#b07219' },
  { name: 'Go',         color: '#00ADD8' },
  { name: 'Rust',       color: '#dea584' },
  { name: 'C/C++',      color: '#555555' },
]
const LANGS_ROW2 = [
  { name: 'C#',     color: '#178600' },
  { name: 'Ruby',   color: '#701516' },
  { name: 'PHP',    color: '#4F5D95' },
  { name: 'Kotlin', color: '#A97BFF' },
  { name: 'Swift',  color: '#F05138' },
  { name: 'Scala',  color: '#c22d40' },
  { name: 'Shell',  color: '#89e051' },
]

const SPECIALIST_AGENTS = [
  { icon: Shield,    cls: 'security',    name: 'Security Agent',    desc: 'Detects vulnerabilities, injection flaws, hardcoded secrets & insecure patterns using Bandit, Semgrep & built-in rules.' },
  { icon: Eye,       cls: 'quality',     name: 'Quality Agent',     desc: 'Analyzes code quality, style violations & maintainability using Pylint, ESLint & language-aware pattern detection.' },
  { icon: Gauge,     cls: 'performance', name: 'Performance Agent', desc: 'Identifies complexity hotspots, bottlenecks & optimization opportunities via Radon, Big-O analysis & pattern rules.' },
  { icon: TestTube2, cls: 'coverage',    name: 'Coverage Agent',    desc: 'Evaluates test coverage, detects missing test files & surfaces critical paths lacking test protection.' },
]

const SYNTHESIS_AGENTS = [
  { icon: Cpu,        cls: 'orchestrate', name: 'Orchestrator',       label: 'Deduplicate & Rank',  desc: 'Cross-validates findings from all 4 specialist agents. Deduplicates near-duplicate issues, resolves conflicts via LLM debate, and assigns final priority scores.' },
  { icon: ShieldCheck, cls: 'verify',    name: 'Verification Agent', label: 'Classify & Confirm',  desc: 'Classifies every ranked issue as Confirmed, Likely, Uncertain, or False Positive using heuristic passes and LLM verification for critical findings.' },
  { icon: Star,       cls: 'review',     name: 'AI Review',          label: 'Score & Summarise',   desc: 'Produces the executive summary, health score (0–100), grade (A–F), top-fix list and hotspot files — weighted by verification confidence, false positives excluded.' },
]

const PREVIEW_ISSUES = [
  { sev: 'critical', agent: 'Security', file: 'auth.py:142',  msg: 'SQL injection via f-string query' },
  { sev: 'high',     agent: 'Security', file: 'views.py:87',  msg: 'Hardcoded secret key in config' },
  { sev: 'medium',   agent: 'Quality',  file: 'models.py:34', msg: 'Missing input validation' },
]

const IMPACT_STATS = [
  { value: 100, prefix: '',   suffix: '%', label: 'Automated Analysis',   isNum: true  },
  { value: 60,  prefix: '< ', suffix: 's', label: 'Full Pipeline Run',    isNum: true  },
  { value: 0,   prefix: '',   suffix: '',  label: 'Manual Review Steps',  isNum: true  },
  { value: 'A – F', prefix: '', suffix: '', label: 'Instant Health Grade', isNum: false },
]

/* ── AnalysisPreview ─────────────────────────────────────────── */
function AnalysisPreview() {
  return (
    <div className="analysis-preview">
      <div className="ap-header">
        <span className="ap-repo"><GitBranch size={13} /> pallets/flask</span>
        <span className="ap-grade grade-b">B</span>
      </div>
      <div className="ap-score-row">
        <span className="ap-score-label">Health Score</span>
        <span className="ap-score-value">82<span className="ap-score-total">/100</span></span>
      </div>
      <div className="ap-divider" />
      <div className="ap-issues">
        {PREVIEW_ISSUES.map(({ sev, agent, file, msg }) => (
          <div key={file} className="ap-issue-row">
            <span className={`ap-sev-dot sev-${sev}`} />
            <div className="ap-issue-body">
              <span className="ap-issue-msg">{msg}</span>
              <span className="ap-issue-meta">{file} · <span className="ap-agent">{agent}</span></span>
            </div>
          </div>
        ))}
      </div>
      <div className="ap-footer">
        <ShieldCheck size={12} />
        14 confirmed · 3 likely · 2 false positive
      </div>
    </div>
  )
}

/* ── Particles ───────────────────────────────────────────────── */
const PARTICLES = Array.from({ length: 20 }, (_, i) => ({
  id:  i,
  top:  `${8  + Math.floor((i * 37 + 11) % 84)}%`,
  left: `${4  + Math.floor((i * 53 + 7)  % 92)}%`,
  dur:  2.8 + (i % 7) * 0.4,
  del:  (i * 0.19) % 1.8,
}))

function Particles() {
  return (
    <div className="particle-field" aria-hidden="true">
      {PARTICLES.map(({ id, top, left, dur, del }) => (
        <motion.div
          key={id}
          className="particle"
          style={{ top, left }}
          animate={{ y: [0, -18, 0] }}
          transition={{ duration: dur, delay: del, repeat: Infinity, ease: 'easeInOut' }}
        />
      ))}
    </div>
  )
}

/* ── AnimatedCounter ─────────────────────────────────────────── */
function AnimatedCounter({ target, prefix = '', suffix = '', duration = 1.8 }) {
  const ref = useRef(null)
  const val = useMotionValue(0)
  const inView = useInView(ref, { once: true, margin: '-60px' })

  useEffect(() => {
    if (!inView) return
    const ctrl = animate(val, target, {
      duration,
      ease: [0.16, 1, 0.3, 1],
      onUpdate(v) {
        if (ref.current) ref.current.textContent = prefix + Math.round(v) + suffix
      },
    })
    return () => ctrl.stop()
  }, [inView, target, prefix, suffix, duration, val])

  return <span ref={ref} className="impact-stat-value">{prefix}0{suffix}</span>
}

/* ── AnimatedStat ────────────────────────────────────────────── */
function AnimatedStat({ stat, index }) {
  const { value, prefix = '', suffix = '', label, isNum } = stat
  return (
    <motion.div className="impact-stat-item" variants={STAGGER_ITEM}>
      {isNum ? (
        <AnimatedCounter target={value} prefix={prefix} suffix={suffix} duration={1.6 + index * 0.15} />
      ) : (
        <span className="impact-stat-value">{value}</span>
      )}
      <span className="impact-stat-label">{label}</span>
    </motion.div>
  )
}

/* ── StepNumber — SVG draw-in ring ──────────────────────────── */
function StepNumber({ n }) {
  const ref = useRef(null)
  const inView = useInView(ref, { once: true, margin: '-60px' })
  return (
    <div ref={ref} className="step-number" style={{ position: 'relative', background: 'none', border: 'none' }}>
      <svg
        width="44" height="44" viewBox="0 0 44 44"
        style={{ position: 'absolute', top: 0, left: 0 }}
        aria-hidden="true"
      >
        <circle cx="22" cy="22" r="20" fill="var(--accent-glow)" stroke="var(--ring-track)" strokeWidth="2" />
        <motion.circle
          cx="22" cy="22" r="20"
          fill="none"
          stroke="var(--accent)"
          strokeWidth="2"
          strokeLinecap="round"
          strokeDasharray="126"
          initial={{ strokeDashoffset: 126 }}
          animate={{ strokeDashoffset: inView ? 0 : 126 }}
          transition={{ duration: 0.8, ease: [0.4, 0, 0.2, 1], delay: 0.1 }}
          style={{ transformOrigin: '22px 22px', transform: 'rotate(-90deg)' }}
        />
      </svg>
      <span style={{ position: 'relative', zIndex: 1, color: 'var(--accent)', fontWeight: 900 }}>{n}</span>
    </div>
  )
}

/* ── Marquee row ─────────────────────────────────────────────── */
function MarqueeTrack({ langs, direction }) {
  const doubled = [...langs, ...langs]
  return (
    <div className={direction === 'left' ? 'marquee-track-left' : 'marquee-track-right'}>
      {doubled.map((lang, i) => (
        <span key={`${lang.name}-${i}`} className="lang-chip">
          <span className="lang-dot" style={{ background: lang.color }} />
          {lang.name}
        </span>
      ))}
    </div>
  )
}

/* ── Typewriter headline ─────────────────────────────────────── */
const HEADLINE = 'Code smarter. Ship safer.'
const HEADLINE_CHARS = HEADLINE.split('')

function TypewriterHeadline() {
  return (
    <motion.h1
      className="hero-title-typewriter"
      variants={STAGGER_CONTAINER}
    >
      {HEADLINE_CHARS.map((ch, i) => (
        <motion.span
          key={i}
          className="tw-char"
          variants={{
            initial: { opacity: 0 },
            animate: { opacity: 1, transition: { duration: 0.01, delay: i * 0.04 } },
          }}
        >
          {ch === ' ' ? '\u00A0' : ch}
        </motion.span>
      ))}
      <motion.span
        className="tw-cursor"
        variants={{
          initial: { opacity: 0 },
          animate: { opacity: 1, transition: { delay: HEADLINE_CHARS.length * 0.04 + 0.2 } },
        }}
        aria-hidden="true"
      />
    </motion.h1>
  )
}

/* ── Viewport config ─────────────────────────────────────────── */
const VP = { once: true, margin: '-80px' }

/* ── HomePage ────────────────────────────────────────────────── */
function HomePage() {
  const navigate = useNavigate()

  return (
    <motion.div
      className="home-page"
      variants={PAGE_TRANSITION}
      initial="initial"
      animate="animate"
      exit="exit"
    >

      {/* ── Hero ─────────────────────────────────────────────── */}
      <div className="hero">
        <div className="hero-orb-1" />
        <div className="hero-orb-2" />
        <div className="hero-orb-3" />
        <Particles />

        <div className="hero-inner">
          <motion.div
            className="hero-content"
            variants={STAGGER_CONTAINER}
            initial="initial"
            animate="animate"
          >
            <motion.div className="hero-badge" variants={STAGGER_ITEM}>
              <Sparkles size={12} />
              7-Agent AI Pipeline
            </motion.div>

            <motion.div variants={STAGGER_ITEM}>
              <TypewriterHeadline />
            </motion.div>

            <motion.p className="hero-subtitle" variants={STAGGER_ITEM}>
              AI-Powered Code Review &amp; Security Analysis
            </motion.p>

            <motion.p className="hero-description" variants={STAGGER_ITEM}>
              4 specialist agents analyse your code in parallel. An Orchestrator
              cross-validates every finding, a Verification agent confirms accuracy,
              and an AI Review agent delivers a graded executive report — fully automated.
            </motion.p>

            <motion.div className="hero-cta" variants={STAGGER_ITEM}>
              <motion.button
                className="btn btn-primary btn-lg"
                onClick={() => navigate('/analyze')}
                {...CARD_TAP}
              >
                <Zap size={20} />
                Analyze Repository
                <ChevronRight size={18} />
              </motion.button>
              <motion.button
                className="btn btn-ghost btn-lg btn-ghost-orange"
                onClick={() => navigate('/jobs')}
                {...CARD_TAP}
              >
                View Past Jobs
              </motion.button>
            </motion.div>
          </motion.div>

          <motion.div
            className="hero-showcase"
            variants={SLIDE_UP}
            initial="initial"
            animate="animate"
          >
            <AnalysisPreview />
          </motion.div>
        </div>
      </div>

      {/* ── Impact Stats Strip ───────────────────────────────── */}
      <motion.div
        className="impact-stats"
        variants={STAGGER_CONTAINER}
        initial="initial"
        whileInView="animate"
        viewport={VP}
      >
        {IMPACT_STATS.map((stat, i) => (
          <AnimatedStat key={stat.label} stat={stat} index={i} />
        ))}
      </motion.div>

      {/* ── Specialist Agents ─────────────────────────────────── */}
      <div className="features">
        <motion.div
          className="section-phase-header"
          variants={FADE_IN}
          initial="initial"
          whileInView="animate"
          viewport={VP}
        >
          <span className="phase-badge phase-badge-analysis">Phase 2 · Parallel Analysis</span>
          <h2 className="section-title">Specialist AI Agents</h2>
          <p className="section-subtitle">All four run simultaneously — no waiting, no bottlenecks.</p>
        </motion.div>

        <motion.div
          className="features-grid"
          variants={STAGGER_CONTAINER}
          initial="initial"
          whileInView="animate"
          viewport={VP}
        >
          {SPECIALIST_AGENTS.map(({ icon: Icon, cls, name, desc }) => (
            <motion.div key={cls} className="feature-card" variants={SLIDE_LEFT} {...CARD_HOVER}>
              <div className={`feature-icon ${cls}`}><Icon size={28} /></div>
              <h3>{name}</h3>
              <p>{desc}</p>
            </motion.div>
          ))}
        </motion.div>
      </div>

      {/* ── Pipeline connector ────────────────────────────────── */}
      <motion.div
        className="pipeline-connector"
        variants={FADE_IN}
        initial="initial"
        whileInView="animate"
        viewport={VP}
      >
        <div className="pipeline-connector-line" />
        <span className="pipeline-connector-label">
          <ArrowRight size={14} />
          findings passed to synthesis
        </span>
        <div className="pipeline-connector-line" />
      </motion.div>

      {/* ── Synthesis Pipeline ────────────────────────────────── */}
      <div className="features features-synthesis">
        <motion.div
          className="section-phase-header"
          variants={FADE_IN}
          initial="initial"
          whileInView="animate"
          viewport={VP}
        >
          <span className="phase-badge phase-badge-synthesis">Phase 3 · Synthesis</span>
          <h2 className="section-title">Synthesis Pipeline</h2>
          <p className="section-subtitle">Three sequential agents refine, verify and grade every finding.</p>
        </motion.div>

        <motion.div
          className="synthesis-grid"
          variants={STAGGER_SLOW}
          initial="initial"
          whileInView="animate"
          viewport={VP}
        >
          {SYNTHESIS_AGENTS.map(({ icon: Icon, cls, name, label, desc }, i) => (
            <React.Fragment key={cls}>
              <motion.div
                className={`feature-card synthesis-card synthesis-card-${cls}`}
                variants={STAGGER_ITEM}
                {...CARD_HOVER}
              >
                <div className={`feature-icon ${cls}`}><Icon size={28} /></div>
                <div className="synthesis-label">{label}</div>
                <h3>{name}</h3>
                <p>{desc}</p>
              </motion.div>
              {i < SYNTHESIS_AGENTS.length - 1 && (
                <div className="synthesis-arrow" aria-hidden="true">
                  <ArrowRight size={20} />
                </div>
              )}
            </React.Fragment>
          ))}
        </motion.div>
      </div>

      {/* ── How It Works ─────────────────────────────────────── */}
      <div className="how-it-works">
        <motion.h2
          className="section-title"
          variants={FADE_IN}
          initial="initial"
          whileInView="animate"
          viewport={VP}
        >
          How It Works
        </motion.h2>

        <motion.div
          className="steps-grid"
          variants={STAGGER_CONTAINER}
          initial="initial"
          whileInView="animate"
          viewport={VP}
        >
          <motion.div className="step-card" variants={STAGGER_ITEM} {...CARD_HOVER}>
            <StepNumber n={1} />
            <h3>Submit</h3>
            <p>Paste a GitHub URL or upload source files. CodeGuardian clones, detects languages, and builds project context in seconds.</p>
          </motion.div>
          <motion.div className="step-card" variants={STAGGER_ITEM} {...CARD_HOVER}>
            <StepNumber n={2} />
            <h3>Analyze &amp; Synthesize</h3>
            <p>4 specialist agents run in parallel, then the Orchestrator deduplicates findings, the Verification agent confirms accuracy, and the AI Review agent grades the result.</p>
          </motion.div>
          <motion.div className="step-card" variants={STAGGER_ITEM} {...CARD_HOVER}>
            <StepNumber n={3} />
            <h3>Report</h3>
            <p>Receive a health score, grade A–F, top fixes, verification breakdown, SARIF export for CI/CD, and a downloadable PDF.</p>
          </motion.div>
        </motion.div>
      </div>

      {/* ── Language Marquee ──────────────────────────────────── */}
      <motion.div
        className="languages-section"
        variants={FADE_IN}
        initial="initial"
        whileInView="animate"
        viewport={VP}
      >
        <h2 className="section-title">
          <Globe size={26} />
          15+ Languages Supported
        </h2>
        <div className="marquee-wrapper" aria-hidden="true">
          <MarqueeTrack langs={LANGS_ROW1} direction="left" />
          <MarqueeTrack langs={LANGS_ROW2} direction="right" />
        </div>
      </motion.div>

      {/* ── CTA ──────────────────────────────────────────────── */}
      <motion.div
        className="cta-section"
        variants={SLIDE_UP}
        initial="initial"
        whileInView="animate"
        viewport={VP}
      >
        <div className="card">
          <h2>Ready to Secure Your Code?</h2>
          <p>Paste a GitHub URL and get a full 7-agent analysis in seconds</p>
          <div className="cta-buttons">
            <motion.button
              className="btn btn-primary btn-lg"
              onClick={() => navigate('/analyze')}
              {...CARD_TAP}
            >
              <Zap size={20} />
              Analyze Repository
            </motion.button>
            <motion.button
              className="btn btn-ghost btn-lg btn-ghost-orange"
              onClick={() => navigate('/watchlist')}
              {...CARD_TAP}
            >
              <GitBranch size={18} />
              Add to Watchlist
            </motion.button>
          </div>
        </div>
      </motion.div>

    </motion.div>
  )
}

export default HomePage

import React, { useState, useEffect, useRef, useCallback, useMemo } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import {
  CheckCircle, XCircle, Clock, AlertTriangle, Shield, Download,
  FileWarning, Flame, AlertOctagon, Info, Eye, Gauge, TestTube2,
  Lightbulb, ArrowLeft, Loader, FileCode, BarChart3, TrendingDown,
  ExternalLink, Copy, ChevronDown, ChevronUp, Hash, ShieldCheck
} from 'lucide-react'
import axios from 'axios'
import { motion, AnimatePresence } from 'framer-motion'
import {
  PAGE_TRANSITION, FADE_IN, SLIDE_UP, STAGGER_CONTAINER, STAGGER_ITEM,
} from '../lib/motionVariants'
import PipelineFlow from '../components/PipelineFlow'

/* ─── Agent meta for the live cards ────────────────────────── */
const AGENTS = [
  { key: 'security',    label: 'Security',     icon: Shield,    color: '#ef4444', bg: 'rgba(239,68,68,.08)',  stepId: 'security' },
  { key: 'quality',     label: 'Quality',      icon: Eye,       color: '#3b82f6', bg: 'rgba(59,130,246,.08)', stepId: 'quality' },
  { key: 'performance', label: 'Performance',  icon: Gauge,     color: '#10b981', bg: 'rgba(16,185,129,.08)', stepId: 'performance' },
  { key: 'coverage',    label: 'Coverage',     icon: TestTube2, color: '#8b5cf6', bg: 'rgba(139,92,246,.08)', stepId: 'coverage' },
  { key: 'orchestrate', label: 'Orchestrator', icon: BarChart3,   color: '#F59E0B', bg: 'rgba(245,158,11,.08)',  stepId: 'orchestrate' },
  { key: 'verify',      label: 'Verification', icon: ShieldCheck, color: '#34D399', bg: 'rgba(52,211,153,.08)',  stepId: 'verify' },
  { key: 'review',      label: 'AI Review',    icon: Lightbulb,   color: '#A78BFA', bg: 'rgba(167,139,250,.08)', stepId: 'review' },
]

function getStepByID(workflow, id) {
  if (!workflow?.phases) return null
  for (const phase of workflow.phases)
    for (const step of phase.steps)
      if (step.id === id) return step
  return null
}

/* ── Executive Review panel ─────────────────────────────────── */
function ExecutiveReview({ review }) {
  if (!review) return null
  const score = review.health_score ?? 0
  const grade = review.grade ?? '?'
  const r = 42
  const circ = 2 * Math.PI * r
  const dash = circ * (score / 100)
  const gradeColor = grade === 'A' ? '#22C55E' : grade === 'B' ? '#22D3EE'
    : grade === 'C' ? '#EAB308' : grade === 'D' ? '#F97316' : '#EF4444'

  return (
    <div className="executive-review glass-card">
      <div style={{ position: 'relative', width: 100, height: 100, flexShrink: 0 }}>
        <svg width="100" height="100" viewBox="0 0 100 100">
          <circle cx="50" cy="50" r={r} fill="none" stroke="var(--ring-track)" strokeWidth="8" />
          <circle cx="50" cy="50" r={r} fill="none"
            stroke={gradeColor}
            strokeWidth="8"
            strokeDasharray={`${dash} ${circ}`}
            strokeLinecap="round"
            transform="rotate(-90 50 50)"
            style={{ transition: 'stroke-dasharray 1s ease' }}
          />
        </svg>
        <div style={{
          position: 'absolute', inset: 0,
          display: 'flex', flexDirection: 'column',
          alignItems: 'center', justifyContent: 'center',
        }}>
          <span style={{ fontSize: '1.5rem', fontWeight: 900, color: gradeColor, lineHeight: 1 }}>{grade}</span>
          <span style={{ fontSize: '0.65rem', color: 'var(--text-muted)' }}>{score}/100</span>
        </div>
      </div>

      <div className="review-details">
        <h3>Executive Review</h3>
        {review.risk_summary && (
          <p className="risk-summary">{review.risk_summary}</p>
        )}
        {review.top_fixes?.length > 0 && (
          <>
            <p style={{ fontSize: '0.78rem', fontWeight: 700, color: 'var(--text-muted)', textTransform: 'uppercase', letterSpacing: '0.5px', margin: '0.75rem 0 0.5rem' }}>Top Fixes</p>
            <ul className="top-fixes">
              {review.top_fixes.slice(0, 5).map((fix, i) => <li key={i}>{fix}</li>)}
            </ul>
          </>
        )}
        {review.priority_areas?.length > 0 && (
          <div style={{ marginTop: '0.75rem', display: 'flex', gap: '0.4rem', flexWrap: 'wrap' }}>
            {review.priority_areas.map((area, i) => (
              <span key={i} style={{
                background: 'var(--accent-glow)', border: '1px solid rgba(99,102,241,0.2)',
                color: 'var(--accent)', fontSize: '0.72rem', fontWeight: 700,
                padding: '0.15rem 0.55rem', borderRadius: '999px',
              }}>{area}</span>
            ))}
          </div>
        )}
      </div>
    </div>
  )
}

/* ═══════════════════════════════════════════════════════════════ */
function ResultsPage() {
  const { jobId } = useParams()
  const navigate = useNavigate()
  const [job, setJob] = useState(null)
  const [results, setResults] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [selectedSeverity, setSelectedSeverity] = useState('all')
  const [selectedVerification, setSelectedVerification] = useState('all')
  const [selectedAgent, setSelectedAgent] = useState('all')
  const [searchText, setSearchText] = useState('')
  const [downloadingPDF, setDownloadingPDF] = useState(false)
  const intervalRef = useRef(null)
  const resultsFetchedRef = useRef(false)

  /* ── Fetch report ONCE ──────────────────────────────────── */
  const fetchResults = useCallback(async () => {
    if (resultsFetchedRef.current) return
    resultsFetchedRef.current = true
    try {
      const res = await axios.get(`/api/report/${jobId}`)
      setResults(res.data)
    } catch (err) {
      console.error('Failed to fetch results:', err)
      resultsFetchedRef.current = false
    }
  }, [jobId])

  /* ── Poll job status ────────────────────────────────────── */
  const fetchJobStatus = useCallback(async () => {
    try {
      const res = await axios.get(`/api/jobs/${jobId}`)
      setJob(res.data)
      if (res.data.status === 'completed') {
        if (intervalRef.current) { clearInterval(intervalRef.current); intervalRef.current = null }
        fetchResults()
        setLoading(false)
      } else if (res.data.status === 'failed') {
        if (intervalRef.current) { clearInterval(intervalRef.current); intervalRef.current = null }
        setError(res.data.error || 'Analysis failed')
        setLoading(false)
      }
    } catch {
      setError('Failed to fetch job status')
      setLoading(false)
      if (intervalRef.current) { clearInterval(intervalRef.current); intervalRef.current = null }
    }
  }, [jobId, fetchResults])

  useEffect(() => {
    resultsFetchedRef.current = false
    fetchJobStatus()
    intervalRef.current = setInterval(fetchJobStatus, 400)
    return () => { if (intervalRef.current) clearInterval(intervalRef.current) }
  }, [jobId]) // eslint-disable-line react-hooks/exhaustive-deps

  /* ── PDF download ───────────────────────────────────────── */
  const downloadPDFReport = async () => {
    try {
      setDownloadingPDF(true)
      const res = await axios.get(`/api/report/${jobId}/pdf`, { responseType: 'blob' })
      const url = window.URL.createObjectURL(new Blob([res.data]))
      const a = document.createElement('a')
      a.href = url
      a.setAttribute('download', `codeguardian_report_${jobId}.pdf`)
      document.body.appendChild(a); a.click(); a.remove()
      window.URL.revokeObjectURL(url)
    } catch {
      alert('Failed to download PDF report.')
    } finally { setDownloadingPDF(false) }
  }

  const formatFilePath = (filePath) => {
    if (!filePath) return ''
    const parts = filePath.replace(/\\/g, '/').split('/')
    return parts.length > 2 ? `…/${parts.slice(-2).join('/')}` : filePath
  }

  const getSeverityIcon = (sev) => {
    switch (sev) {
      case 'CRITICAL': return <AlertOctagon size={18} className="icon-critical" />
      case 'HIGH':     return <Flame size={18} className="icon-high" />
      case 'MEDIUM':   return <AlertTriangle size={18} className="icon-medium" />
      case 'LOW':      return <Info size={18} className="icon-low" />
      default:         return null
    }
  }

  const reviewData = job?.results?.review || results?.review || null
  const allIssues = useMemo(() => job?.results?.issues || results?.issues || [], [job, results])

  const normalizeAgent = (issue) => {
    const a = (issue.agent || issue.agent_name || '').toLowerCase()
    if (a.includes('security'))    return 'security'
    if (a.includes('quality'))     return 'quality'
    if (a.includes('performance')) return 'performance'
    if (a.includes('coverage'))    return 'coverage'
    return null
  }

  const liveCounts = useMemo(() => {
    if (job?.status === 'completed' && job?.results) {
      return { total: job.results.total_issues, critical: job.results.critical, high: job.results.high, medium: job.results.medium, low: job.results.low }
    }
    return {
      total: allIssues.length,
      critical: allIssues.filter(i => i.severity === 'CRITICAL').length,
      high:     allIssues.filter(i => i.severity === 'HIGH').length,
      medium:   allIssues.filter(i => i.severity === 'MEDIUM').length,
      low:      allIssues.filter(i => i.severity === 'LOW').length,
    }
  }, [job, allIssues])

  const filteredIssues = useMemo(() => allIssues.filter(i => {
    const sevOk   = selectedSeverity === 'all' || i.severity === selectedSeverity
    const verOk   = selectedVerification === 'all' || i.verification_status === selectedVerification
    const agentOk = selectedAgent === 'all' || normalizeAgent(i) === selectedAgent
    const textOk  = !searchText || (
      (i.title || i.type || '').toLowerCase().includes(searchText.toLowerCase()) ||
      (i.description || i.tool_message || '').toLowerCase().includes(searchText.toLowerCase()) ||
      (i.file || i.file_path || '').toLowerCase().includes(searchText.toLowerCase())
    )
    return sevOk && verOk && agentOk && textOk
  }), [allIssues, selectedSeverity, selectedVerification, selectedAgent, searchText])

  /* ── Loading ────────────────────────────────────────────── */
  if (loading && !job) {
    return (
      <motion.div
        className="results-page"
        variants={PAGE_TRANSITION}
        initial="initial"
        animate="animate"
        exit="exit"
      >
        <div className="page-header">
          <h1>Analysis Results</h1>
          <p className="job-id-label">Job <code>{jobId.slice(0, 8)}</code></p>
        </div>
        <motion.div
          className="pipeline-skeleton"
          variants={SLIDE_UP}
          initial="initial"
          animate="animate"
        >
          <div className="skel-header">
            <div className="skel-dot skel-pulse" />
            <span>Connecting to pipeline…</span>
          </div>
          <div className="skel-canvas">
            {['Setup', 'Analysis', 'Synthesis', 'Report'].map((label, i) => (
              <React.Fragment key={label}>
                <div className="skel-phase">
                  <span className="skel-phase-label">{label}</span>
                  <div className={`skel-node ${i === 0 ? 'skel-active' : ''}`}>
                    <div className="skel-icon skel-pulse" />
                    <div className="skel-lines">
                      <div className="skel-line skel-w60" />
                      <div className="skel-line skel-w40" />
                    </div>
                  </div>
                </div>
                {i < 3 && <div className="skel-arrow skel-pulse">→</div>}
              </React.Fragment>
            ))}
          </div>
        </motion.div>
      </motion.div>
    )
  }

  /* ── Error ──────────────────────────────────────────────── */
  if (error) {
    return (
      <motion.div
        className="results-page"
        variants={PAGE_TRANSITION}
        initial="initial"
        animate="animate"
        exit="exit"
      >
        <motion.div
          className="glass-card"
          variants={SLIDE_UP}
          initial="initial"
          animate="animate"
        >
          <div className="alert alert-error">
            <XCircle size={24} />
            <div><h3>Analysis Failed</h3><p>{error}</p></div>
          </div>
          <button className="btn btn-primary" onClick={() => navigate('/analyze')}>
            <ArrowLeft size={18} /> New Analysis
          </button>
        </motion.div>
      </motion.div>
    )
  }

  /* ═══════════════════════════════════════════════════════════
     MAIN RENDER
     ═══════════════════════════════════════════════════════════ */
  return (
    <motion.div
      className="results-page"
      variants={PAGE_TRANSITION}
      initial="initial"
      animate="animate"
      exit="exit"
    >
      <div className="page-header">
        <h1>Analysis Results</h1>
        <p className="job-id-label">Job <code>{jobId.slice(0, 8)}</code></p>
      </div>

      {/* ── Workflow pipeline (interactive React Flow) ─── */}
      {job?.workflow && (
        <PipelineFlow workflow={job.workflow} progress={job.progress} />
      )}

      {/* ── Agent-by-agent live cards ─── */}
      {job && (
        <motion.div
          className="agent-live-grid"
          variants={STAGGER_CONTAINER}
          initial="initial"
          animate="animate"
        >
          {AGENTS.map(({ key, label, icon: Icon, color, bg, stepId }) => {
            const step   = getStepByID(job.workflow, stepId)
            const status = step?.status || 'pending'
            const issues = job.results?.by_agent?.[key] ?? step?.issues_found ?? 0
            const detail = step?.detail || ''
            const dur    = step?.duration

            return (
              <motion.div key={key} className={`agent-live-card alc-${status}`} variants={STAGGER_ITEM}>
                <div className="alc-bar" style={{ background: color }}>
                  {status === 'running' && <div className="alc-bar-sweep" style={{ background: `linear-gradient(90deg, transparent, ${color}, transparent)` }} />}
                </div>
                <div className="alc-inner">
                  <div className="alc-head">
                    <div className="alc-icon" style={{ background: bg, color }}>
                      {status === 'running'
                        ? <Loader size={20} className="n8n-spin" />
                        : status === 'completed'
                        ? <CheckCircle size={20} />
                        : <Icon size={20} />}
                    </div>
                    <div className="alc-titles">
                      <span className="alc-name">{label}</span>
                      <span className={`alc-badge alc-badge-${status}`}>
                        {status.charAt(0).toUpperCase() + status.slice(1)}
                      </span>
                    </div>
                  </div>
                  {(key !== 'orchestrate' && key !== 'review') && (
                    <div className="alc-metrics">
                      <span className="alc-count" style={{ color }}>{issues}</span>
                      <span className="alc-count-label">issues</span>
                    </div>
                  )}
                  {detail && <p className="alc-detail">{detail}</p>}
                  {dur != null && <p className="alc-dur">{dur}s</p>}
                </div>
              </motion.div>
            )
          })}
        </motion.div>
      )}

      {/* ── Simple in-progress card (fallback when no workflow) ─── */}
      {job && job.status !== 'completed' && !job.workflow && (
        <div className="glass-card">
          <div className="status-indicator">
            <Clock size={32} className="status-icon running" />
            <div><h3>Analysis in Progress</h3><p>{job.current_step}</p></div>
          </div>
          <div className="progress-bar">
            <div className="progress-fill" style={{ width: `${job.progress}%` }} />
          </div>
          <p className="text-center">{job.progress}% Complete</p>
        </div>
      )}

      {/* ═══ COMPLETED ═══ */}
      {job?.status === 'completed' && job.results && (
        <>
          {/* ── Executive Review ─── */}
          <motion.div variants={SLIDE_UP} initial="initial" animate="animate">
            <ExecutiveReview review={reviewData} />
          </motion.div>

          {/* ── Summary Hero Card ─── */}
          <motion.div
            className="report-summary-card"
            variants={SLIDE_UP}
            initial="initial"
            animate="animate"
          >
            <div className="summary-header">
              <div className="summary-left">
                <div className={`summary-health-ring ${job.results.critical > 0 ? 'health-critical' : job.results.high > 0 ? 'health-warning' : 'health-good'}`}>
                  <span className="health-score">
                    {job.results.critical > 0 ? '!' : job.results.high > 0 ? '⚠' : '✓'}
                  </span>
                </div>
                <div className="summary-info">
                  <h2 className="summary-title">Analysis Complete</h2>
                  <p className="summary-subtitle">
                    {job.results.files_analyzed} files scanned • {job.results.total_issues} issues found
                    {job.results.languages && ` • ${Object.keys(job.results.languages).length} languages`}
                  </p>
                </div>
              </div>
              <button className="btn btn-primary btn-download" onClick={downloadPDFReport} disabled={downloadingPDF}>
                <Download size={16} />
                {downloadingPDF ? 'Generating…' : 'Export PDF'}
              </button>
            </div>

            {/* Severity breakdown bar */}
            {job.results.total_issues > 0 && (
              <div className="severity-breakdown">
                <div className="severity-bar-track">
                  {[
                    { key: 'critical', count: job.results.critical, color: 'var(--critical)' },
                    { key: 'high',     count: job.results.high,     color: 'var(--high)' },
                    { key: 'medium',   count: job.results.medium,   color: 'var(--medium)' },
                    { key: 'low',      count: job.results.low,      color: 'var(--low)' },
                  ].map(s => s.count > 0 && (
                    <div key={s.key} className="severity-bar-segment"
                         style={{ width: `${(s.count / job.results.total_issues) * 100}%`, background: s.color }}
                         title={`${s.count} ${s.key}`} />
                  ))}
                </div>
                <div className="severity-bar-legend">
                  {[
                    { key: 'critical', label: 'Critical', count: job.results.critical, color: 'var(--critical)' },
                    { key: 'high',     label: 'High',     count: job.results.high,     color: 'var(--high)' },
                    { key: 'medium',   label: 'Medium',   count: job.results.medium,   color: 'var(--medium)' },
                    { key: 'low',      label: 'Low',      count: job.results.low,      color: 'var(--low)' },
                  ].filter(s => s.count > 0).map(s => (
                    <span key={s.key} className="legend-item">
                      <span className="legend-dot" style={{ background: s.color }} />
                      {s.label}: {s.count}
                    </span>
                  ))}
                </div>
              </div>
            )}
          </motion.div>

          {/* Stat Cards */}
          <motion.div
            className="stats-grid"
            variants={STAGGER_CONTAINER}
            initial="initial"
            animate="animate"
          >
            {[
              { cls: 'stat-total',    icon: BarChart3,    n: job.results.total_issues, label: 'Total Issues', sub: job.results.files_analyzed ? `${job.results.files_analyzed} files` : null },
              { cls: 'stat-critical', icon: AlertOctagon, n: job.results.critical,     label: 'Critical' },
              { cls: 'stat-high',     icon: Flame,        n: job.results.high,         label: 'High' },
              { cls: 'stat-medium',   icon: AlertTriangle,n: job.results.medium,       label: 'Medium' },
              { cls: 'stat-low',      icon: Info,         n: job.results.low,          label: 'Low' },
            ].map(s => (
              <motion.div
                key={s.cls}
                className={`stat-card ${s.cls}`}
                variants={STAGGER_ITEM}
                onClick={() => setSelectedSeverity(s.cls === 'stat-total' ? 'all' : s.label.toUpperCase())}
                style={{ cursor: 'pointer' }}
              >
                <div className="stat-icon-wrapper"><s.icon className="stat-icon" size={24} /></div>
                <div className="stat-details">
                  <div className="stat-number">{s.n}</div>
                  <div className="stat-label">{s.label}</div>
                  {s.sub && <div className="stat-sub">{s.sub}</div>}
                </div>
              </motion.div>
            ))}
          </motion.div>

          {/* ── Agent Breakdown Cards ─── */}
          {job.results.by_agent && (
            <div className="agent-breakdown">
              <h3 className="section-label"><FileCode size={16} /> Issues by Agent
                <span style={{ fontSize: '0.72rem', fontWeight: 400, color: 'var(--text-muted)', marginLeft: 8 }}>click to filter</span>
              </h3>
              <motion.div
                className="agent-breakdown-grid"
                variants={STAGGER_CONTAINER}
                initial="initial"
                animate="animate"
              >
                {AGENTS.filter(a => a.key !== 'orchestrate' && a.key !== 'review' && a.key !== 'verify').map(({ key, label, icon: Icon, color, bg }) => {
                  const count   = job.results.by_agent[key] ?? 0
                  const active  = selectedAgent === key
                  return (
                    <motion.div
                      key={key}
                      className={`agent-breakdown-card ${active ? 'abd-active' : ''}`}
                      variants={STAGGER_ITEM}
                      style={{ cursor: 'pointer', outline: active ? `2px solid ${color}` : 'none' }}
                      onClick={() => setSelectedAgent(a => a === key ? 'all' : key)}
                      role="button" tabIndex={0}
                      onKeyDown={e => e.key === 'Enter' && setSelectedAgent(a => a === key ? 'all' : key)}
                    >
                      <div className="abd-icon" style={{ background: bg, color }}>
                        <Icon size={18} />
                      </div>
                      <div className="abd-info">
                        <span className="abd-name">{label}</span>
                        <span className="abd-count" style={{ color }}>{count} issues</span>
                      </div>
                      <div className="abd-bar-track">
                        <div className="abd-bar-fill" style={{
                          width: job.results.total_issues > 0 ? `${(count / job.results.total_issues) * 100}%` : '0%',
                          background: color
                        }} />
                      </div>
                    </motion.div>
                  )
                })}
              </motion.div>
            </div>
          )}

          {/* ── Verification Breakdown ─── */}
          {job.results.verification && (
            <motion.div
              className="verification-breakdown glass-card"
              variants={SLIDE_UP}
              initial="initial"
              animate="animate"
            >
              <h3 className="section-label"><ShieldCheck size={16} /> Verification Breakdown</h3>
              <div className="ver-grid">
                {[
                  { k: 'confirmed',     l: 'Confirmed',      color: '#22C55E', icon: '✓' },
                  { k: 'likely',        l: 'Likely',         color: '#22D3EE', icon: '~' },
                  { k: 'uncertain',     l: 'Uncertain',      color: '#EAB308', icon: '?' },
                  { k: 'false_positive',l: 'False Positive', color: '#94A3B8', icon: '✗' },
                ].map(({ k, l, color, icon }) => {
                  const n = job.results.verification[k] ?? 0
                  return (
                    <div key={k} className={`ver-card ${selectedVerification === k ? 'ver-card-active' : ''}`}
                         style={{ '--ver-color': color }}
                         onClick={() => setSelectedVerification(v => v === k ? 'all' : k)}
                         role="button" tabIndex={0}
                         onKeyDown={e => e.key === 'Enter' && setSelectedVerification(v => v === k ? 'all' : k)}>
                      <span className="ver-icon">{icon}</span>
                      <span className="ver-count">{n}</span>
                      <span className="ver-label">{l}</span>
                    </div>
                  )
                })}
              </div>
            </motion.div>
          )}

        </>
      )}

      {/* ── Issues — shown live during analysis and in full after completion ── */}
      {allIssues.length > 0 && (
        <>
          {job?.status !== 'completed' && (
            <motion.div
              className="glass-card live-discovery-banner"
              variants={SLIDE_UP}
              initial="initial"
              animate="animate"
              style={{ display: 'flex', alignItems: 'center', gap: '0.6rem', padding: '0.75rem 1.2rem', color: 'var(--accent)' }}
            >
              <Loader size={14} className="n8n-spin" />
              <span>Live discovery — <b>{allIssues.length}</b> issues found so far, updating as agents scan…</span>
            </motion.div>
          )}

          {/* Filter + Search */}
          <div className="glass-card filter-card">
            <div className="filter-bar">
              <h3><Hash size={18} style={{ verticalAlign: 'middle', marginRight: 6 }} />Issues Found</h3>
              <input
                className="filter-search"
                placeholder="Search issues…"
                value={searchText}
                onChange={e => setSearchText(e.target.value)}
              />
            </div>
            <div className="severity-filters" style={{ marginTop: '1rem' }}>
              {[
                { k: 'all',      l: 'All',      c: liveCounts.total },
                { k: 'CRITICAL', l: 'Critical',  c: liveCounts.critical },
                { k: 'HIGH',     l: 'High',      c: liveCounts.high },
                { k: 'MEDIUM',   l: 'Medium',    c: liveCounts.medium },
                { k: 'LOW',      l: 'Low',       c: liveCounts.low },
              ].map(f => (
                <button key={f.k} className={`filter-btn ${selectedSeverity === f.k ? 'active' : ''}`} onClick={() => setSelectedSeverity(f.k)}>
                  {f.l} ({f.c})
                </button>
              ))}
            </div>
            {(selectedVerification !== 'all' || selectedAgent !== 'all') && (
              <div style={{ marginTop: '0.5rem', display: 'flex', alignItems: 'center', gap: '0.5rem', flexWrap: 'wrap' }}>
                {selectedVerification !== 'all' && (
                  <>
                    <span style={{ fontSize: '0.72rem', color: 'var(--text-muted)' }}>Verification:</span>
                    <button className="filter-btn active" onClick={() => setSelectedVerification('all')}>
                      {selectedVerification.replace('_', ' ')} ×
                    </button>
                  </>
                )}
                {selectedAgent !== 'all' && (
                  <>
                    <span style={{ fontSize: '0.72rem', color: 'var(--text-muted)' }}>Agent:</span>
                    <button className="filter-btn active" onClick={() => setSelectedAgent('all')}
                            style={{ '--filter-btn-active': AGENTS.find(a => a.key === selectedAgent)?.color }}>
                      {AGENTS.find(a => a.key === selectedAgent)?.label} ×
                    </button>
                  </>
                )}
              </div>
            )}
          </div>

          {/* Issues list — AnimatePresence crossfades on filter change */}
          <div className="issues-list">
            <AnimatePresence mode="wait">
              <motion.div
                key={`${selectedSeverity}|${selectedVerification}|${selectedAgent}`}
                variants={FADE_IN}
                initial="initial"
                animate="animate"
                exit="exit"
              >
                {filteredIssues.length === 0 ? (
                  <div className="no-issues-found">
                    <CheckCircle size={64} className="success-icon" />
                    <h3>{allIssues.length === 0 ? '🎉 No issues found!' : 'No issues for this filter'}</h3>
                    <p>{allIssues.length === 0 ? 'All checks passed. Your code looks great!' : 'Try selecting a different severity level.'}</p>
                  </div>
                ) : (
                  filteredIssues.map((issue, idx) => (
                    <div key={idx} className={`issue-card issue-sev-${(issue.severity || '').toLowerCase()}`}>
                      <div className="issue-header">
                        <div className="issue-title">
                          {getSeverityIcon(issue.severity)}
                          <h4>{issue.title || issue.type}</h4>
                        </div>
                        <div className="issue-badges">
                          {issue.debate_summary && (
                            <span className="orchestrator-badge">⚖ Debated</span>
                          )}
                          {issue.final_priority != null && (
                            <span className="priority-badge">P{issue.final_priority}</span>
                          )}
                          {issue.verification_status && (
                            <span className={`ver-badge ver-badge-${issue.verification_status}`}
                                  title={issue.verification_reason || issue.verification_status}>
                              {issue.verification_status === 'confirmed'      ? '✓ Confirmed'
                               : issue.verification_status === 'likely'       ? '~ Likely'
                               : issue.verification_status === 'uncertain'    ? '? Uncertain'
                               : issue.verification_status === 'false_positive'? '✗ FP'
                               : issue.verification_status}
                            </span>
                          )}
                          <span className={`severity-badge severity-${(issue.severity || '').toLowerCase()}`}>
                            {issue.severity}
                          </span>
                        </div>
                      </div>

                      <div className="issue-meta">
                        {(() => {
                          const agentKey = normalizeAgent(issue)
                          const agentMeta = agentKey && AGENTS.find(a => a.key === agentKey)
                          return agentMeta ? (
                            <span className="issue-agent-tag"
                                  style={{ background: agentMeta.bg, color: agentMeta.color, borderColor: agentMeta.color }}
                                  onClick={() => setSelectedAgent(k => k === agentKey ? 'all' : agentKey)}
                                  role="button" tabIndex={0}
                                  onKeyDown={e => e.key === 'Enter' && setSelectedAgent(k => k === agentKey ? 'all' : agentKey)}
                                  title={`Filter by ${agentMeta.label} agent`}>
                              <agentMeta.icon size={11} style={{ marginRight: 3 }} />
                              {agentMeta.label}
                            </span>
                          ) : null
                        })()}
                        <span className="issue-category">{issue.category}</span>
                        {issue.rule_id && <span className="issue-rule">{issue.rule_id}</span>}
                        {issue.time_complexity && (
                          <span className="issue-complexity" title="Time Complexity">
                            <Gauge size={11} style={{ marginRight: 2, verticalAlign: 'middle' }} />
                            TC: {issue.time_complexity}
                          </span>
                        )}
                        {issue.space_complexity && (
                          <span className="issue-complexity" title="Space Complexity">
                            <BarChart3 size={11} style={{ marginRight: 2, verticalAlign: 'middle' }} />
                            SC: {issue.space_complexity}
                          </span>
                        )}
                        {(issue.file || issue.file_path) && (
                          <span className="issue-location" title={issue.file || issue.file_path}>
                            <FileCode size={11} style={{ marginRight: 3, verticalAlign: 'middle' }} />
                            {formatFilePath(issue.file || issue.file_path)}{(issue.line || issue.line_number) ? `:${issue.line || issue.line_number}` : ''}
                          </span>
                        )}
                      </div>

                      <p className="issue-description">{issue.description || issue.tool_message}</p>

                      {/* Debate summary callout */}
                      {issue.debate_summary && (
                        <div className="debate-callout">
                          <span className="debate-callout-label">⚖ LLM Debate:</span>
                          <span>{issue.debate_summary}</span>
                        </div>
                      )}

                      {/* Orchestrator notes */}
                      {issue.orchestrator_notes && (
                        <div className="orch-notes">
                          🔀 {issue.orchestrator_notes}
                        </div>
                      )}

                      {issue.code_snippet && (
                        <div className="code-snippet-wrapper">
                          <div className="code-snippet-header">
                            <span>Code</span>
                            {(issue.line || issue.line_number) && <span className="code-line-num">Line {issue.line || issue.line_number}</span>}
                          </div>
                          <pre className="code-snippet"><code>{issue.code_snippet}</code></pre>
                        </div>
                      )}

                      {issue.recommendation && (
                        <div className="issue-recommendation">
                          <strong><Lightbulb size={14} style={{ verticalAlign: 'middle', marginRight: 4 }} /> Recommendation:</strong>
                          <p>{issue.recommendation}</p>
                        </div>
                      )}

                      {issue.optimization_hint && issue.optimization_hint !== issue.recommendation && (
                        <div className="issue-optimization">
                          <strong><TrendingDown size={14} style={{ verticalAlign: 'middle', marginRight: 4 }} /> Optimization:</strong>
                          <p>{issue.optimization_hint}</p>
                        </div>
                      )}
                    </div>
                  ))
                )}
              </motion.div>
            </AnimatePresence>
          </div>
        </>
      )}
    </motion.div>
  )
}

export default ResultsPage

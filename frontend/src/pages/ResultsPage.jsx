import React, { useState, useEffect, useRef, useCallback } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { 
  CheckCircle, XCircle, Clock, AlertTriangle, Shield, Download,
  FileWarning, Flame, AlertOctagon, Info, Eye, Gauge, TestTube2,
  Lightbulb, ArrowLeft, Loader, FileCode, BarChart3, TrendingDown,
  ExternalLink, Copy, ChevronDown, ChevronUp, Hash
} from 'lucide-react'
import axios from 'axios'
import WorkflowTracker from '../components/WorkflowTracker'
import '../components/WorkflowTracker.css'

/* ─── Agent meta for the live cards ────────────────────────── */
const AGENTS = [
  { key: 'security',    label: 'Security',    icon: Shield,    color: '#ef4444', bg: 'rgba(239,68,68,.08)',  stepId: 'security' },
  { key: 'quality',     label: 'Quality',     icon: Eye,       color: '#3b82f6', bg: 'rgba(59,130,246,.08)', stepId: 'quality' },
  { key: 'performance', label: 'Performance', icon: Gauge,     color: '#10b981', bg: 'rgba(16,185,129,.08)', stepId: 'performance' },
  { key: 'coverage',    label: 'Coverage',    icon: TestTube2, color: '#8b5cf6', bg: 'rgba(139,92,246,.08)', stepId: 'coverage' },
]

function getStepByID(workflow, id) {
  if (!workflow?.phases) return null
  for (const phase of workflow.phases)
    for (const step of phase.steps)
      if (step.id === id) return step
  return null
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
  const [downloadingPDF, setDownloadingPDF] = useState(false)
  const intervalRef = useRef(null)
  const resultsFetchedRef = useRef(false)   // ← prevents infinite re-fetch

  /* ── Fetch report ONCE ──────────────────────────────────── */
  const fetchResults = useCallback(async () => {
    if (resultsFetchedRef.current) return
    resultsFetchedRef.current = true
    try {
      const res = await axios.get(`/api/report/${jobId}`)
      setResults(res.data)
    } catch (err) {
      console.error('Failed to fetch results:', err)
      resultsFetchedRef.current = false     // allow retry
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
    fetchJobStatus()                           // first fetch immediately
    intervalRef.current = setInterval(fetchJobStatus, 1200) // faster polling
    return () => { if (intervalRef.current) clearInterval(intervalRef.current) }
  }, [jobId]) // eslint-disable-line react-hooks/exhaustive-deps

  /* ── PDF download ───────────────────────────────────────── */
  const downloadPDFReport = async () => {
    try {
      setDownloadingPDF(true)
      const res = await axios.get(`http://localhost:8000/api/report/${jobId}/pdf`, { responseType: 'blob' })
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

  /* ── Severity icon ──────────────────────────────────────── */
  const getSeverityIcon = (sev) => {
    switch (sev) {
      case 'CRITICAL': return <AlertOctagon size={18} className="icon-critical" />
      case 'HIGH':     return <Flame size={18} className="icon-high" />
      case 'MEDIUM':   return <AlertTriangle size={18} className="icon-medium" />
      case 'LOW':      return <Info size={18} className="icon-low" />
      default:         return null
    }
  }

  const allIssues = job?.results?.issues || results?.issues || []
  const filteredIssues = allIssues.filter(i => selectedSeverity === 'all' || i.severity === selectedSeverity)

  /* ── Loading ────────────────────────────────────────────── */
  if (loading && !job) {
    return (
      <div className="results-page">
        <div className="page-header">
          <h1>Analysis Results</h1>
          <p className="job-id-label">Job <code>{jobId.slice(0, 8)}</code></p>
        </div>

        {/* Skeleton pipeline preview */}
        <div className="pipeline-skeleton">
          <div className="skel-header">
            <div className="skel-dot skel-pulse" />
            <span>Connecting to pipeline…</span>
          </div>
          <div className="skel-canvas">
            {['Setup', 'Analysis', 'Report'].map((label, i) => (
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
                  {label === 'Analysis' && (
                    <>
                      <div className="skel-node"><div className="skel-icon" /><div className="skel-lines"><div className="skel-line skel-w50" /><div className="skel-line skel-w30" /></div></div>
                      <div className="skel-node"><div className="skel-icon" /><div className="skel-lines"><div className="skel-line skel-w70" /><div className="skel-line skel-w40" /></div></div>
                      <div className="skel-node"><div className="skel-icon" /><div className="skel-lines"><div className="skel-line skel-w55" /><div className="skel-line skel-w35" /></div></div>
                    </>
                  )}
                </div>
                {i < 2 && <div className="skel-arrow skel-pulse">→</div>}
              </React.Fragment>
            ))}
          </div>
        </div>
      </div>
    )
  }

  /* ── Error ──────────────────────────────────────────────── */
  if (error) {
    return (
      <div className="results-page">
        <div className="glass-card">
          <div className="alert alert-error">
            <XCircle size={24} />
            <div><h3>Analysis Failed</h3><p>{error}</p></div>
          </div>
          <button className="btn btn-primary" onClick={() => navigate('/analyze')}>
            <ArrowLeft size={18} /> New Analysis
          </button>
        </div>
      </div>
    )
  }

  /* ═══════════════════════════════════════════════════════════
     MAIN RENDER
     ═══════════════════════════════════════════════════════════ */
  return (
    <div className="results-page">
      <div className="page-header">
        <h1>Analysis Results</h1>
        <p className="job-id-label">Job <code>{jobId.slice(0, 8)}</code></p>
      </div>

      {/* ── Workflow pipeline ─── */}
      {job?.workflow && (
        <WorkflowTracker workflow={job.workflow} progress={job.progress} currentStep={job.current_step} />
      )}

      {/* ── Agent-by-agent live cards ─── */}
      {job && (
        <div className="agent-live-grid">
          {AGENTS.map(({ key, label, icon: Icon, color, bg, stepId }) => {
            const step   = getStepByID(job.workflow, stepId)
            const status = step?.status || 'pending'
            const issues = job.results?.by_agent?.[key] ?? step?.issues_found ?? 0
            const detail = step?.detail || ''
            const dur    = step?.duration

            return (
              <div key={key} className={`agent-live-card alc-${status}`}>
                {/* accent bar */}
                <div className="alc-bar" style={{ background: color }}>
                  {status === 'running' && <div className="alc-bar-sweep" style={{ background: `linear-gradient(90deg, transparent, ${color}, transparent)` }} />}
                </div>

                <div className="alc-inner">
                  <div className="alc-head">
                    <div className="alc-icon" style={{ background: bg, color }}>
                      {status === 'running'
                        ? <Loader size={20} className="wf-spin" />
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

                  <div className="alc-metrics">
                    <span className="alc-count" style={{ color }}>{issues}</span>
                    <span className="alc-count-label">issues</span>
                  </div>

                  {detail && <p className="alc-detail">{detail}</p>}
                  {dur != null && <p className="alc-dur">{dur}s</p>}
                </div>
              </div>
            )
          })}
        </div>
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
          {/* ── Summary Hero Card ─── */}
          <div className="report-summary-card">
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
                    { key: 'critical', count: job.results.critical, color: 'var(--danger)' },
                    { key: 'high',     count: job.results.high,     color: 'var(--high)' },
                    { key: 'medium',   count: job.results.medium,   color: 'var(--warning)' },
                    { key: 'low',      count: job.results.low,      color: 'var(--success)' },
                  ].map(s => s.count > 0 && (
                    <div key={s.key} className="severity-bar-segment"
                         style={{ width: `${(s.count / job.results.total_issues) * 100}%`, background: s.color }}
                         title={`${s.count} ${s.key}`} />
                  ))}
                </div>
                <div className="severity-bar-legend">
                  {[
                    { key: 'critical', label: 'Critical', count: job.results.critical, color: 'var(--danger)' },
                    { key: 'high',     label: 'High',     count: job.results.high,     color: 'var(--high)' },
                    { key: 'medium',   label: 'Medium',   count: job.results.medium,   color: 'var(--warning)' },
                    { key: 'low',      label: 'Low',      count: job.results.low,      color: 'var(--success)' },
                  ].filter(s => s.count > 0).map(s => (
                    <span key={s.key} className="legend-item">
                      <span className="legend-dot" style={{ background: s.color }} />
                      {s.label}: {s.count}
                    </span>
                  ))}
                </div>
              </div>
            )}
          </div>

          {/* Stat Cards */}
          <div className="stats-grid">
            {[
              { cls: 'stat-total',    icon: BarChart3,    n: job.results.total_issues, label: 'Total Issues', sub: job.results.files_analyzed ? `${job.results.files_analyzed} files` : null },
              { cls: 'stat-critical', icon: AlertOctagon, n: job.results.critical,     label: 'Critical' },
              { cls: 'stat-high',     icon: Flame,        n: job.results.high,         label: 'High' },
              { cls: 'stat-medium',   icon: AlertTriangle,n: job.results.medium,       label: 'Medium' },
              { cls: 'stat-low',      icon: Info,         n: job.results.low,           label: 'Low' },
            ].map(s => (
              <div key={s.cls} className={`stat-card ${s.cls}`}
                   onClick={() => setSelectedSeverity(s.cls === 'stat-total' ? 'all' : s.label.toUpperCase())}
                   style={{ cursor: 'pointer' }}>
                <div className="stat-icon-wrapper"><s.icon className="stat-icon" size={24} /></div>
                <div className="stat-details">
                  <div className="stat-number">{s.n}</div>
                  <div className="stat-label">{s.label}</div>
                  {s.sub && <div className="stat-sub">{s.sub}</div>}
                </div>
              </div>
            ))}
          </div>

          {/* ── Agent Breakdown Cards ─── */}
          {job.results.by_agent && (
            <div className="agent-breakdown">
              <h3 className="section-label"><FileCode size={16} /> Agent Breakdown</h3>
              <div className="agent-breakdown-grid">
                {AGENTS.map(({ key, label, icon: Icon, color, bg }) => {
                  const count = job.results.by_agent[key] ?? 0
                  return (
                    <div key={key} className="agent-breakdown-card">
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
                    </div>
                  )
                })}
              </div>
            </div>
          )}

          {/* Filter + Download */}
          <div className="glass-card filter-card">
            <div className="filter-bar">
              <h3><Hash size={18} style={{ verticalAlign: 'middle', marginRight: 6 }} />Issues Found</h3>
            </div>

            <div className="severity-filters" style={{ marginTop: '1rem' }}>
              {[
                { k: 'all',      l: 'All',      c: job.results.total_issues },
                { k: 'CRITICAL', l: 'Critical',  c: job.results.critical },
                { k: 'HIGH',     l: 'High',      c: job.results.high },
                { k: 'MEDIUM',   l: 'Medium',    c: job.results.medium },
                { k: 'LOW',      l: 'Low',       c: job.results.low },
              ].map(f => (
                <button key={f.k} className={`filter-btn ${selectedSeverity === f.k ? 'active' : ''}`} onClick={() => setSelectedSeverity(f.k)}>
                  {f.l} ({f.c})
                </button>
              ))}
            </div>
          </div>

          {/* Issues list */}
          <div className="issues-list">
            {filteredIssues.length === 0 ? (
              <div className="no-issues-found">
                <CheckCircle size={64} className="success-icon" />
                <h3>{allIssues.length === 0 ? '🎉 No issues found!' : 'No issues for this filter'}</h3>
                <p>{allIssues.length === 0 ? 'All checks passed. Your code looks great!' : 'Try selecting a different severity level.'}</p>
              </div>
            ) : (
              filteredIssues.map((issue, idx) => (
                <div key={idx} className={`issue-card issue-sev-${issue.severity.toLowerCase()}`}>
                  <div className="issue-header">
                    <div className="issue-title">
                      {getSeverityIcon(issue.severity)}
                      <h4>{issue.title}</h4>
                    </div>
                    <span className={`severity-badge severity-${issue.severity.toLowerCase()}`}>
                      {issue.severity}
                    </span>
                  </div>

                  <div className="issue-meta">
                    <span className="issue-category">{issue.category}</span>
                    {issue.agent && <span className="issue-agent">{issue.agent}</span>}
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
                    {issue.file && (
                      <span className="issue-location">
                        <FileCode size={11} style={{ marginRight: 3, verticalAlign: 'middle' }} />
                        {issue.file}{issue.line ? `:${issue.line}` : ''}
                      </span>
                    )}
                  </div>

                  <p className="issue-description">{issue.description}</p>

                  {issue.code_snippet && (
                    <div className="code-snippet-wrapper">
                      <div className="code-snippet-header">
                        <span>Code</span>
                        {issue.line && <span className="code-line-num">Line {issue.line}</span>}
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
          </div>
        </>
      )}
    </div>
  )
}

export default ResultsPage

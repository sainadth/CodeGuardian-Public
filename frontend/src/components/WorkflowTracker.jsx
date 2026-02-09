import React, { useMemo } from 'react'
import {
  GitBranch, Search, Settings, Shield, CheckCircle, Zap, Layers,
  BarChart2, FileText, Loader, AlertCircle, Clock, Eye, Gauge,
  TestTube2, ArrowRight, Play, XCircle,
} from 'lucide-react'

/* ─── Icon map ──────────────────────────────────────────────── */
const ICON_MAP = {
  'git-branch':   GitBranch,
  'search':       Search,
  'settings':     Settings,
  'shield':       Shield,
  'check-circle': Eye,
  'zap':          Zap,
  'layers':       TestTube2,
  'bar-chart':    BarChart2,
  'file-text':    FileText,
}

/* ─── Agent color map ──────────────────────────────────────── */
const AGENT_COLORS = {
  security:    { color: '#ff453a', bg: 'rgba(255,69,58,.12)',  glow: 'rgba(255,69,58,.20)' },
  quality:     { color: '#0a84ff', bg: 'rgba(10,132,255,.12)', glow: 'rgba(10,132,255,.20)' },
  performance: { color: '#30d158', bg: 'rgba(48,209,88,.12)',  glow: 'rgba(48,209,88,.20)' },
  coverage:    { color: '#bf5af2', bg: 'rgba(191,90,242,.12)', glow: 'rgba(191,90,242,.20)' },
}

/* ─── Status colors ────────────────────────────────────────── */
const STATUS_STYLES = {
  pending:   { color: 'rgba(255,255,255,.25)', ring: 'rgba(255,255,255,.04)', border: 'transparent' },
  running:   { color: '#64d2ff',               ring: 'rgba(0,122,255,.12)',   border: 'rgba(0,122,255,.15)' },
  completed: { color: '#30d158',               ring: 'rgba(48,209,88,.12)',   border: 'rgba(48,209,88,.10)' },
  failed:    { color: '#ff453a',               ring: 'rgba(255,69,58,.12)',   border: 'rgba(255,69,58,.15)' },
  skipped:   { color: 'rgba(255,255,255,.15)', ring: 'rgba(255,255,255,.02)', border: 'transparent' },
}

/* ─── Status icon helper ───────────────────────────────────── */
function StatusIcon({ status, iconName, size = 20 }) {
  if (status === 'running')   return <Loader size={size} className="n8n-spin" />
  if (status === 'completed') return <CheckCircle size={size} />
  if (status === 'failed')    return <XCircle size={size} />
  const Icon = ICON_MAP[iconName] || Settings
  return <Icon size={size} />
}

/* ═══════════════════════════════════════════════════════════════
   PHASE BLOCK — a visual group of steps
   ═══════════════════════════════════════════════════════════════ */
function PhaseBlock({ phase, isLast }) {
  const phaseStatus = useMemo(() => {
    const steps = phase.steps || []
    if (steps.some(s => s.status === 'failed'))    return 'failed'
    if (steps.some(s => s.status === 'running'))   return 'running'
    if (steps.every(s => s.status === 'completed')) return 'completed'
    return 'pending'
  }, [phase.steps])

  const sts = STATUS_STYLES[phaseStatus]

  return (
    <>
      <div className={`n8n-phase n8n-phase-${phaseStatus}`}>
        {/* Phase header */}
        <div className="n8n-phase-label">
          <span className="n8n-phase-dot" style={{ background: sts.color }} />
          <span>{phase.label}</span>
        </div>

        {/* Step nodes inside the phase */}
        <div className="n8n-phase-nodes">
          {phase.steps.map((step, si) => {
            const agentColor = AGENT_COLORS[step.id]
            return (
              <StepNode
                key={step.id}
                step={step}
                agentColor={agentColor}
                isLast={si === phase.steps.length - 1}
              />
            )
          })}
        </div>
      </div>

      {/* Phase connector arrow */}
      {!isLast && (
        <div className={`n8n-phase-connector n8n-conn-${phaseStatus}`}>
          <div className="n8n-conn-line" />
          <ArrowRight size={14} />
        </div>
      )}
    </>
  )
}

/* ═══════════════════════════════════════════════════════════════
   STEP NODE — individual n8n-style node card
   ═══════════════════════════════════════════════════════════════ */
function StepNode({ step, agentColor }) {
  const sts = STATUS_STYLES[step.status] || STATUS_STYLES.pending
  const accentColor = agentColor?.color || sts.color
  const durationLabel =
    step.duration != null ? `${step.duration}s` : step.status === 'running' ? '…' : ''

  return (
    <div className={`n8n-node n8n-node-${step.status}`}
         style={{
           '--node-accent':  accentColor,
           '--node-ring-bg': agentColor?.bg || sts.ring,
           '--node-glow':    agentColor?.glow || 'transparent',
           borderColor:      step.status === 'running' ? (agentColor?.glow || sts.border) : sts.border,
         }}>
      {/* Top accent stripe */}
      <div className="n8n-node-stripe" style={{ background: accentColor }}>
        {step.status === 'running' && (
          <div className="n8n-stripe-sweep"
               style={{ background: `linear-gradient(90deg, transparent, ${accentColor}, transparent)` }} />
        )}
      </div>

      {/* Node body */}
      <div className="n8n-node-body">
        {/* Icon ring */}
        <div className="n8n-node-icon" style={{ background: agentColor?.bg || sts.ring, color: accentColor }}>
          <StatusIcon status={step.status} iconName={step.icon} size={18} stepId={step.id} />
        </div>

        {/* Label + detail */}
        <div className="n8n-node-info">
          <span className="n8n-node-label">{step.label}</span>
          {step.detail && <span className="n8n-node-detail">{step.detail}</span>}
        </div>

        {/* Right side meta */}
        <div className="n8n-node-meta">
          {step.issues_found > 0 && (
            <span className="n8n-issues-pill">{step.issues_found}</span>
          )}
          {durationLabel && <span className="n8n-duration">{durationLabel}</span>}
        </div>
      </div>

      {/* Running glow ring */}
      {step.status === 'running' && <div className="n8n-node-glow" />}
    </div>
  )
}

/* ═══════════════════════════════════════════════════════════════
   MAIN TRACKER
   ═══════════════════════════════════════════════════════════════ */
function WorkflowTracker({ workflow, progress, currentStep }) {
  if (!workflow) return null

  const { phases, files_total, files_done, current_file, languages } = workflow

  const totalSteps  = phases.reduce((sum, p) => sum + p.steps.length, 0)
  const doneSteps   = phases.reduce((sum, p) => sum + p.steps.filter(s => s.status === 'completed').length, 0)
  const allDone     = doneSteps === totalSteps

  /* Build a better files label: during analysis show per-agent progress,
     at completion show total files analyzed */
  const filesLabel = useMemo(() => {
    if (!files_total) return ''
    if (allDone) return `${files_total} files analyzed`
    if (files_done > 0) return `${files_done}/${files_total} files analyzed`
    return `${files_total} files queued`
  }, [files_total, files_done, allDone])

  return (
    <div className="n8n-tracker">
      {/* ── Header bar ─────────────────────────────────────── */}
      <div className="n8n-header">
        <div className="n8n-header-left">
          {allDone
            ? <CheckCircle size={16} className="n8n-done-icon" />
            : <Play size={16} className="n8n-pulse" />
          }
          <span className="n8n-header-title">Execution Pipeline</span>
          <span className={`n8n-step-counter ${allDone ? 'n8n-counter-done' : ''}`}>
            {doneSteps}/{totalSteps} steps
          </span>
        </div>
        <div className="n8n-header-right">
          {current_file && (
            <span className="n8n-current-file" title={current_file}>
              <FileText size={12} />
              {current_file}
            </span>
          )}
          <span className="n8n-pct">{progress}%</span>
        </div>
      </div>

      {/* ── Main progress bar ──────────────────────────────── */}
      <div className="n8n-progress-track">
        <div className="n8n-progress-fill" style={{ width: `${progress}%` }} />
      </div>

      {/* ── Languages bar ──────────────────────────────────── */}
      {files_total > 0 && (
        <div className="n8n-files-bar">
          <span className="n8n-files-label">{filesLabel}</span>
          {languages && Object.keys(languages).length > 0 && (
            <div className="n8n-lang-pills">
              {Object.entries(languages).map(([lang, count]) => (
                <span key={lang} className="n8n-lang-pill">
                  {lang} <small>({count})</small>
                </span>
              ))}
            </div>
          )}
        </div>
      )}

      {/* ── Pipeline canvas ────────────────────────────────── */}
      <div className="n8n-canvas">
        {phases.map((phase, pi) => (
          <PhaseBlock
            key={phase.id}
            phase={phase}
            isLast={pi === phases.length - 1}
          />
        ))}
      </div>
    </div>
  )
}

export default WorkflowTracker

/**
 * PipelineFlow – interactive React Flow pipeline visualiser.
 * Each analysis step is a draggable node; edges show execution order.
 * Analysis-phase agents (security/quality/performance/coverage) fan into
 * parallel vertical lanes, then converge before the synthesis phase.
 */
import React, { useEffect, useRef, useMemo, useState, useCallback } from 'react'
import ReactFlow, {
  Background,
  Controls,
  Handle,
  Position,
  useNodesState,
  useEdgesState,
  useReactFlow,
} from 'reactflow'
import 'reactflow/dist/style.css'
import {
  CheckCircle, XCircle, Loader, Shield, Eye, Gauge, TestTube2,
  GitBranch, Search, Settings, BarChart2, FileText, Zap, Package, Play,
  Cpu, Star, Clock, ShieldCheck, Focus, Pause,
} from 'lucide-react'
import './PipelineFlow.css'

/* ── Icon map (matches workflow step icon strings) ─────────── */
const ICON_MAP = {
  'git-branch':    GitBranch,
  'search':        Search,
  'settings':      Settings,
  'shield':        Shield,
  'check-circle':  Eye,
  'zap':           Zap,
  'layers':        TestTube2,
  'bar-chart':     BarChart2,
  'file-text':     FileText,
  'package':       Package,
  'cpu':           Cpu,
  'star':          Star,
  'shield-check':  ShieldCheck,
}

/* ── Per-step accent colours ───────────────────────────────── */
const ACCENT = {
  clone:       { color: '#64d2ff', bg: 'rgba(100,210,255,.12)' },
  detect:      { color: '#64d2ff', bg: 'rgba(100,210,255,.12)' },
  context:     { color: '#64d2ff', bg: 'rgba(100,210,255,.12)' },
  deps:        { color: '#ff9f0a', bg: 'rgba(255,159,10,.12)'  },
  security:    { color: '#ff453a', bg: 'rgba(255,69,58,.12)'   },
  quality:     { color: '#0a84ff', bg: 'rgba(10,132,255,.12)'  },
  performance: { color: '#30d158', bg: 'rgba(48,209,88,.12)'   },
  coverage:    { color: '#bf5af2', bg: 'rgba(191,90,242,.12)'  },
  aggregate:   { color: '#ff9f0a', bg: 'rgba(255,159,10,.12)'  },
  generate:    { color: '#ffd60a', bg: 'rgba(255,214,10,.12)'  },
  orchestrate: { color: '#F59E0B', bg: 'rgba(245,158,11,.12)'  },
  verify:      { color: '#34D399', bg: 'rgba(52,211,153,.12)'  },
  review:      { color: '#A78BFA', bg: 'rgba(167,139,250,.12)' },
}

const STATUS_COLOR = {
  pending:   '#444',
  running:   '#64d2ff',
  completed: '#30d158',
  failed:    '#ff453a',
}

/* ── The 4 analysis agents that run in parallel ────────────── */
const PARALLEL_AGENTS = new Set(['security', 'quality', 'performance', 'coverage'])
const PARALLEL_Y = { security: -120, quality: -40, performance: 40, coverage: 120 }

/* ── Theme-aware edge colours ──────────────────────────────── */
function getEdgeColors() {
  const isLight = typeof document !== 'undefined' &&
    document.documentElement.getAttribute('data-theme') === 'light'
  return {
    pending:   isLight ? 'rgba(0,0,0,0.14)'      : 'rgba(255,255,255,0.10)',
    running:   isLight ? 'rgba(0,120,200,.55)'    : 'rgba(100,210,255,.45)',
    completed: isLight ? 'rgba(22,163,74,.45)'    : 'rgba(48,209,88,.35)',
  }
}

/* ── Layout: split steps into pre / parallel / post groups ─── */
function buildLayout(steps) {
  const pre  = []
  const par  = []
  const post = []
  let seenPar = false

  for (const s of steps) {
    if (PARALLEL_AGENTS.has(s.id)) {
      seenPar = true
      par.push(s)
    } else if (seenPar) {
      post.push(s)
    } else {
      pre.push(s)
    }
  }

  const H_GAP   = 255   // gap between sequential nodes
  const PAR_PRE = 80    // extra padding before parallel group
  const PAR_POST= 80    // extra padding after parallel group
  const positions = {}
  let x = 0

  for (const s of pre) {
    positions[s.id] = { x, y: 0 }
    x += H_GAP
  }

  if (par.length) {
    x += PAR_PRE
    for (const s of par) {
      positions[s.id] = { x, y: PARALLEL_Y[s.id] ?? 0 }
    }
    x += H_GAP + PAR_POST
  }

  for (const s of post) {
    positions[s.id] = { x, y: 0 }
    x += H_GAP
  }

  return { positions, pre, par, post }
}

/* ── Build edges with fork / join around parallel group ────── */
function buildEdges(pre, par, post) {
  const ec = getEdgeColors()
  const edge = (src, tgt, extra = {}) => ({
    id:       `e-${src}-${tgt}`,
    source:   src,
    target:   tgt,
    animated: false,
    style:    { stroke: ec.pending, strokeWidth: 1.5, ...extra },
  })

  const edges = []

  // Sequential pre-parallel
  for (let i = 0; i < pre.length - 1; i++)
    edges.push(edge(pre[i].id, pre[i + 1].id))

  if (par.length) {
    if (pre.length) {
      // Fork: last pre → each parallel agent
      const lastPre = pre[pre.length - 1]
      for (const ps of par) edges.push(edge(lastPre.id, ps.id))
    }
    if (post.length) {
      // Join: each parallel agent → first post
      const firstPost = post[0]
      for (const ps of par) edges.push(edge(ps.id, firstPost.id))
    }
  } else if (pre.length && post.length) {
    // No parallel group — direct pre → post
    edges.push(edge(pre[pre.length - 1].id, post[0].id))
  }

  // Sequential post-parallel
  for (let i = 0; i < post.length - 1; i++)
    edges.push(edge(post[i].id, post[i + 1].id))

  return edges
}

/* ── Custom node ───────────────────────────────────────────── */
function PipelineNode({ data }) {
  const { step } = data
  const status  = step?.status || 'pending'
  const ac      = ACCENT[step?.id] || {}
  const accent  = ac.color || STATUS_COLOR[status]
  const iconBg  = ac.bg    || 'rgba(255,255,255,.06)'
  const Icon    = ICON_MAP[step?.icon] || Settings

  return (
    <>
      <Handle type="target" position={Position.Left}
              style={{ opacity: 0, pointerEvents: 'none' }} />

      <div className={`pfn pfn-${status}`}
           style={{ '--pfn-accent': accent }}>

        {/* Top accent stripe */}
        <div className="pfn-stripe">
          {status === 'running' && <div className="pfn-sweep" />}
        </div>

        {/* Body */}
        <div className="pfn-body">
          <div className="pfn-icon" style={{ background: iconBg, color: accent }}>
            {status === 'running'
              ? <Loader size={15} className="n8n-spin" />
              : status === 'completed'
              ? <CheckCircle size={15} />
              : status === 'failed'
              ? <XCircle size={15} />
              : <Icon size={15} />}
          </div>

          <div className="pfn-info">
            <span className="pfn-label">{step?.label}</span>
            {step?.detail && (
              <span className="pfn-detail" title={step.detail}>{step.detail}</span>
            )}
          </div>

          <div className="pfn-right">
            {step?.issues_found > 0 && (
              <span className="pfn-pill">{step.issues_found}</span>
            )}
            {step?.duration != null && (
              <span className="pfn-dur">{step.duration}s</span>
            )}
            {status === 'running' && step?.duration == null && (
              <span className="pfn-dur">…</span>
            )}
          </div>
        </div>

        {status === 'running' && <div className="pfn-glow" />}
      </div>

      <Handle type="source" position={Position.Right}
              style={{ opacity: 0, pointerEvents: 'none' }} />
    </>
  )
}

const nodeTypes = { pipeline: PipelineNode }

/* ── Auto-zoom controller: centers on the running node ─────── */
function FlowController({ steps, followActive, isProgrammaticMove }) {
  const { fitView, getNode, setCenter } = useReactFlow()
  const prevFocusKey = useRef(null)
  const hasFocused   = useRef(false)

  useEffect(() => {
    if (!followActive) return
    const running = steps.find(s => s.status === 'running')

    // Fallback: when polling misses very short "running" windows,
    // focus the most recently active step (by finished/started timestamp).
    let targetStep = running
    let focusKey
    let isParallel

    if (targetStep) {
      isParallel = PARALLEL_AGENTS.has(targetStep.id)
      focusKey = isParallel ? '__parallel__' : targetStep.id
    } else {
      const recent = [...steps]
        .filter(s => (s.started_at != null) || (s.finished_at != null))
        .sort((a, b) => {
          const aTs = Number(a.finished_at ?? a.started_at ?? 0)
          const bTs = Number(b.finished_at ?? b.started_at ?? 0)
          return bTs - aTs
        })[0]

      if (!recent) return
      targetStep = recent
      isParallel = PARALLEL_AGENTS.has(targetStep.id)
      const activityTs = Number(targetStep.finished_at ?? targetStep.started_at ?? 0)
      focusKey = isParallel ? `__parallel__:${activityTs}` : `${targetStep.id}:${activityTs}`
    }

    if (focusKey === prevFocusKey.current) return
    prevFocusKey.current = focusKey

    const delay = hasFocused.current ? 100 : 280
    hasFocused.current = true

    if (isParallel) {
      // Fit all 4 parallel agents into view together
      const nodeIds = steps
        .filter(s => PARALLEL_AGENTS.has(s.id))
        .map(s => ({ id: s.id }))
      // Flag as programmatic so onMoveStart doesn't pause follow mode
      isProgrammaticMove.current = true
      setTimeout(() => {
        fitView({ nodes: nodeIds, duration: 700, padding: 0.32, maxZoom: 1.0 })
        setTimeout(() => { isProgrammaticMove.current = false }, 800)
      }, delay)
    } else {
      // Use getNode + setCenter — avoids fitView's silent failure when
      // node dimensions are not yet measured (single-node bounds = zero → no-op).
      // getNode returns position from state (always available after init).
      const targetId = targetStep.id
      isProgrammaticMove.current = true
      setTimeout(() => {
        const node = getNode(targetId)
        if (!node) { isProgrammaticMove.current = false; return }
        const cx = node.position.x + (node.width  ?? 195) / 2
        const cy = node.position.y + (node.height ?? 60)  / 2
        setCenter(cx, cy, { zoom: 1.25, duration: 700 })
        setTimeout(() => { isProgrammaticMove.current = false }, 800)
      }, delay)
    }
  }, [steps, fitView, getNode, setCenter, followActive, isProgrammaticMove])

  return null
}

/* ── Status legend ─────────────────────────────────────────── */
const LEGEND = [
  { status: 'pending',   label: 'Pending',   color: 'rgba(255,255,255,.3)' },
  { status: 'running',   label: 'Running',   color: '#64d2ff'              },
  { status: 'completed', label: 'Done',      color: '#30d158'              },
  { status: 'failed',    label: 'Failed',    color: '#ff453a'              },
]

/* ═══════════════════════════════════════════════════════════
   MAIN COMPONENT
   ═══════════════════════════════════════════════════════════ */
function PipelineFlow({ workflow, progress }) {
  /* Flatten all phase steps into a single ordered array */
  const steps = useMemo(() => {
    if (!workflow?.phases) return []
    return workflow.phases.flatMap(p => p.steps)
  }, [workflow])

  const [nodes, setNodes, onNodesChange] = useNodesState([])
  const [edges, setEdges, onEdgesChange] = useEdgesState([])
  const initialized = useRef(false)

  /* ── Follow toggle state ── */
  const [followActive, setFollowActive] = useState(true)
  const pauseTimer = useRef(null)
  /* Ref shared with FlowController — true while a programmatic camera move is
     in flight so onMoveStart doesn't disable follow mode for its own moves. */
  const isProgrammaticMove = useRef(false)

  /* Pause follow only on user-initiated pan/zoom; auto-resume after 30s */
  const handleMoveStart = useCallback((event) => {
    // React Flow passes null for internal/programmatic camera moves.
    if (!event || isProgrammaticMove.current) return
    setFollowActive(false)
    clearTimeout(pauseTimer.current)
    pauseTimer.current = setTimeout(() => setFollowActive(true), 30_000)
  }, [])

  useEffect(() => () => clearTimeout(pauseTimer.current), [])

  useEffect(() => {
    if (!steps.length) return

    if (!initialized.current) {
      initialized.current = true

      const { positions, pre, par, post } = buildLayout(steps)

      setNodes(steps.map(step => ({
        id:        step.id,
        type:      'pipeline',
        position:  positions[step.id] || { x: 0, y: 0 },
        data:      { step },
        draggable: true,
      })))

      setEdges(buildEdges(pre, par, post))
    } else {
      /* Subsequent updates — preserve drag positions, only update data + edge styles */
      setNodes(prev => prev.map(n => {
        const s = steps.find(x => x.id === n.id)
        return s ? { ...n, data: { step: s } } : n
      }))

      const ec = getEdgeColors()
      setEdges(prev => prev.map(e => {
        const src = steps.find(x => x.id === e.source)
        const running = src?.status === 'running'
        return {
          ...e,
          animated: running,
          style: {
            stroke: src?.status === 'completed'
              ? ec.completed
              : running
              ? ec.running
              : ec.pending,
            strokeWidth: running ? 2 : 1.5,
          },
        }
      }))
    }
  }, [steps]) // eslint-disable-line react-hooks/exhaustive-deps

  if (!workflow || !steps.length) return null

  const { files_total, files_done, current_file, languages } = workflow
  const doneSteps = steps.filter(s => s.status === 'completed').length
  const allDone   = doneSteps === steps.length
  const isRunning = steps.some(s => s.status === 'running')

  return (
    <div className="pf-wrapper">
      {/* ── Header ────────────────────────────────── */}
      <div className="pf-header">
        <div className="pf-header-left">
          {allDone
            ? <CheckCircle size={14} style={{ color: '#30d158' }} />
            : <Play size={14} style={{ opacity: 0.55 }} />}
          <span className="pf-title">Execution Pipeline</span>
          <span className={`pf-counter ${allDone ? 'pf-counter-done' : ''}`}>
            {doneSteps}/{steps.length} steps
          </span>
        </div>
        <div className="pf-header-right">
          {current_file && (
            <span className="pf-file" title={current_file}>
              <FileText size={11} /> {current_file}
            </span>
          )}
          {files_total > 0 && (
            <span className="pf-files">{files_done ?? 0}/{files_total} files</span>
          )}
          <span className="pf-pct">{progress}%</span>
          {/* Follow toggle — only shown while pipeline is running */}
          {isRunning && (
            <button
              className={`pf-follow-btn ${followActive ? 'pf-follow-active' : ''}`}
              onClick={() => { setFollowActive(f => !f); clearTimeout(pauseTimer.current) }}
              title={followActive ? 'Pause auto-follow' : 'Resume auto-follow'}
            >
              {followActive ? <Focus size={12} /> : <Pause size={12} />}
              <span>{followActive ? 'Following' : 'Paused'}</span>
            </button>
          )}
        </div>
      </div>

      {/* ── Progress bar ──────────────────────────── */}
      <div className="pf-progress-track">
        <div className="pf-progress-fill" style={{ width: `${progress}%` }} />
      </div>

      {/* ── Language pills ────────────────────────── */}
      {languages && Object.keys(languages).length > 0 && (
        <div className="pf-langs">
          {Object.entries(languages).map(([lang, count]) => (
            <span key={lang} className="pf-lang">
              {lang} <small>({count})</small>
            </span>
          ))}
        </div>
      )}

      {/* ── React Flow canvas ─────────────────────── */}
      <div className="pf-canvas">
        <ReactFlow
          nodes={nodes}
          edges={edges}
          onNodesChange={onNodesChange}
          onEdgesChange={onEdgesChange}
          nodeTypes={nodeTypes}
          fitView
          fitViewOptions={{ padding: 0.28, maxZoom: 0.95 }}
          minZoom={0.1}
          maxZoom={2}
          deleteKeyCode={null}
          proOptions={{ hideAttribution: true }}
          onMoveStart={handleMoveStart}
        >
          <FlowController steps={steps} followActive={followActive} isProgrammaticMove={isProgrammaticMove} />
          <Background
            color="rgba(255,255,255,.022)"
            gap={24}
            size={1}
            variant="dots"
          />
          <Controls showInteractive={false} className="pf-controls" />
        </ReactFlow>
      </div>

      {/* ── Legend + hint ─────────────────────────── */}
      <div className="pf-footer">
        <div className="pf-legend">
          {LEGEND.map(({ status, label, color }) => (
            <span key={status} className="pf-legend-item">
              <span className="pf-legend-dot" style={{ background: color }} />
              {label}
            </span>
          ))}
        </div>
        <span className="pf-hint">Drag nodes · Scroll to zoom</span>
      </div>
    </div>
  )
}

export default PipelineFlow

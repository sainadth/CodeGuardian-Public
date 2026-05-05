import React, { useState, useEffect, useCallback } from 'react'
import { useNavigate } from 'react-router-dom'
import {
  BookMarked, Plus, Trash2, Play, RefreshCw, ExternalLink,
  CheckCircle, AlertTriangle, AlertOctagon, Clock, Loader,
} from 'lucide-react'
import axios from 'axios'
import { motion, AnimatePresence } from 'framer-motion'
import {
  PAGE_TRANSITION, FADE_IN, SLIDE_UP, STAGGER_CONTAINER, STAGGER_ITEM,
} from '../lib/motionVariants'

/* ── Status dot colour based on last job issues ─────────────── */
function statusClass(repo) {
  if (!repo.last_job_id) return 'status-ok'
  return 'status-ok'
}

export default function WatchlistPage() {
  const navigate = useNavigate()
  const [repos, setRepos] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [adding, setAdding] = useState(false)
  const [newUrl, setNewUrl] = useState('')
  const [newFreq, setNewFreq] = useState('manual')
  const [runningIds, setRunningIds] = useState(new Set())

  const fetchRepos = useCallback(async () => {
    try {
      const res = await axios.get('/api/watchlist')
      setRepos(res.data.repos || [])
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to load watchlist')
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => { fetchRepos() }, [fetchRepos])

  const handleAdd = async (e) => {
    e.preventDefault()
    if (!newUrl.trim()) return
    setAdding(true)
    try {
      await axios.post('/api/watchlist', { repo_url: newUrl.trim(), frequency: newFreq })
      setNewUrl('')
      setNewFreq('manual')
      await fetchRepos()
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to add repo')
    } finally {
      setAdding(false)
    }
  }

  const handleDelete = async (id) => {
    if (!confirm('Remove this repo from watchlist?')) return
    try {
      await axios.delete(`/api/watchlist/${id}`)
      setRepos(prev => prev.filter(r => r.id !== id))
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to remove')
    }
  }

  const handleFreqChange = async (id, freq) => {
    try {
      const res = await axios.patch(`/api/watchlist/${id}`, { frequency: freq })
      setRepos(prev => prev.map(r => r.id === id ? res.data : r))
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to update frequency')
    }
  }

  const handleRunNow = async (repo) => {
    if (runningIds.has(repo.id)) return
    setRunningIds(prev => new Set(prev).add(repo.id))
    try {
      const groqKey = import.meta.env.VITE_GROQ_API_KEY || ''
      const payload = { repo_url: repo.repo_url }
      if (groqKey) payload.groq_api_key = groqKey
      const res = await axios.post('/api/analyze/github', payload)
      navigate(`/results/${res.data.job_id}`)
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to start analysis')
      setRunningIds(prev => { const s = new Set(prev); s.delete(repo.id); return s })
    }
  }

  const formatDate = (iso) => {
    if (!iso) return 'Never'
    return new Date(iso).toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' })
  }

  return (
    <motion.div
      className="watchlist-page"
      variants={PAGE_TRANSITION}
      initial="initial"
      animate="animate"
      exit="exit"
    >
      <div className="page-header">
        <h1 style={{ display: 'flex', alignItems: 'center', gap: '0.6rem' }}>
          <BookMarked size={28} style={{ color: 'var(--accent)' }} />
          Watchlist
        </h1>
        <p style={{ color: 'var(--text-muted)', marginTop: '0.3rem' }}>
          Monitor repositories and track issues over time
        </p>
      </div>

      {/* Error alert — animates in/out */}
      <AnimatePresence>
        {error && (
          <motion.div
            key="error"
            className="alert alert-error"
            style={{ marginBottom: '1rem' }}
            variants={SLIDE_UP}
            initial="initial"
            animate="animate"
            exit="exit"
          >
            <AlertTriangle size={18} />
            {error}
            <button
              onClick={() => setError('')}
              style={{ marginLeft: 'auto', background: 'none', border: 'none', cursor: 'pointer', color: 'var(--critical)' }}
            >
              ✕
            </button>
          </motion.div>
        )}
      </AnimatePresence>

      {/* ── Add repo form ──────────────────────────────────────── */}
      <form className="add-repo-form" onSubmit={handleAdd}>
        <div className="form-group" style={{ flex: 1, minWidth: 240 }}>
          <label className="form-label">Repository URL</label>
          <input
            className="form-input"
            type="url"
            placeholder="https://github.com/owner/repo"
            value={newUrl}
            onChange={e => setNewUrl(e.target.value)}
            required
          />
        </div>
        <div className="form-group" style={{ minWidth: 140 }}>
          <label className="form-label">Frequency</label>
          <select
            className="freq-select form-input"
            value={newFreq}
            onChange={e => setNewFreq(e.target.value)}
          >
            <option value="manual">Manual</option>
            <option value="daily">Daily</option>
            <option value="weekly">Weekly</option>
          </select>
        </div>
        <button
          type="submit"
          className="btn btn-primary"
          disabled={adding}
          style={{ alignSelf: 'flex-end', marginBottom: '1.5rem' }}
        >
          {adding ? <Loader size={16} className="n8n-spin" /> : <Plus size={16} />}
          {adding ? 'Adding…' : 'Add Repo'}
        </button>
      </form>

      {/* ── Watchlist content ──────────────────────────────────── */}
      <AnimatePresence mode="wait">
        {loading ? (
          <motion.div
            key="loading"
            style={{ textAlign: 'center', padding: '3rem', color: 'var(--text-muted)' }}
            variants={FADE_IN}
            initial="initial"
            animate="animate"
            exit="exit"
          >
            <Loader size={32} className="n8n-spin" style={{ margin: '0 auto 1rem', display: 'block' }} />
            Loading watchlist…
          </motion.div>
        ) : repos.length === 0 ? (
          <motion.div
            key="empty"
            className="empty-state glass-card"
            variants={SLIDE_UP}
            initial="initial"
            animate="animate"
            exit="exit"
          >
            <BookMarked size={48} style={{ color: 'var(--accent)', margin: '0 auto 1rem', display: 'block', opacity: 0.5 }} />
            <h3>No repos in watchlist</h3>
            <p style={{ color: 'var(--text-muted)' }}>Add a GitHub repository above to start monitoring it.</p>
          </motion.div>
        ) : (
          <motion.div
            key="list"
            className="watchlist-list"
            variants={STAGGER_CONTAINER}
            initial="initial"
            animate="animate"
          >
            <AnimatePresence>
              {repos.map(repo => {
                const isRunning = runningIds.has(repo.id)
                return (
                  <motion.div
                    key={repo.id}
                    className="watched-card glass-card"
                    style={{ marginBottom: 0 }}
                    variants={STAGGER_ITEM}
                    exit={{ opacity: 0, x: -24, transition: { duration: 0.18 } }}
                    layout
                  >
                    <div className="watched-card-left">
                      <div style={{ display: 'flex', alignItems: 'center', gap: '0.6rem' }}>
                        <div className={`watched-status-dot ${statusClass(repo)}`} title="Status" />
                        <span className="watched-url">{repo.repo_url}</span>
                        <a
                          href={repo.repo_url}
                          target="_blank"
                          rel="noopener noreferrer"
                          style={{ color: 'var(--text-muted)' }}
                          onClick={e => e.stopPropagation()}
                        >
                          <ExternalLink size={13} />
                        </a>
                      </div>
                      <div className="watched-meta">
                        <span style={{ display: 'flex', alignItems: 'center', gap: '0.3rem' }}>
                          <Clock size={12} />
                          Last scan: {formatDate(repo.last_run_at)}
                        </span>
                        {repo.last_job_id && (
                          <button
                            onClick={() => navigate(`/results/${repo.last_job_id}`)}
                            style={{ background: 'none', border: 'none', cursor: 'pointer', color: 'var(--accent)', fontSize: '0.8rem', padding: 0 }}
                          >
                            View last report →
                          </button>
                        )}
                      </div>
                    </div>

                    <div className="watched-actions">
                      <select
                        className="freq-select"
                        value={repo.frequency}
                        onChange={e => handleFreqChange(repo.id, e.target.value)}
                        title="Scan frequency"
                      >
                        <option value="manual">Manual</option>
                        <option value="daily">Daily</option>
                        <option value="weekly">Weekly</option>
                      </select>

                      <button
                        className="btn btn-primary"
                        style={{ padding: '0.45rem 0.9rem', fontSize: '0.82rem' }}
                        onClick={() => handleRunNow(repo)}
                        disabled={isRunning}
                        title="Run analysis now"
                      >
                        {isRunning
                          ? <><Loader size={14} className="n8n-spin" /> Running…</>
                          : <><Play size={14} /> Run Now</>
                        }
                      </button>

                      <button
                        className="btn btn-ghost"
                        style={{ padding: '0.45rem 0.55rem' }}
                        onClick={() => handleDelete(repo.id)}
                        title="Remove from watchlist"
                      >
                        <Trash2 size={15} style={{ color: 'var(--critical)' }} />
                      </button>
                    </div>
                  </motion.div>
                )
              })}
            </AnimatePresence>
          </motion.div>
        )}
      </AnimatePresence>
    </motion.div>
  )
}

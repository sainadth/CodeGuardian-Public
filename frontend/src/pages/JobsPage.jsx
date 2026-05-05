import React, { useState, useEffect } from 'react'
import { useNavigate, Link } from 'react-router-dom'
import { Clock, CheckCircle, XCircle, Loader, Trash2, Eye, LogIn, UserPlus } from 'lucide-react'
import axios from 'axios'
import { motion, AnimatePresence } from 'framer-motion'
import {
  PAGE_TRANSITION, FADE_IN, SLIDE_UP, STAGGER_CONTAINER, STAGGER_ITEM,
} from '../lib/motionVariants'
import { useAuth } from '../contexts/AuthContext'

function JobsPage() {
  const navigate = useNavigate()
  const { user, loading: authLoading } = useAuth()
  const [jobs, setJobs] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    if (authLoading) return
    if (!user) {
      setLoading(false)
      return
    }

    let mounted = true

    const fetchJobs = async () => {
      try {
        const response = await axios.get('/api/jobs')
        if (mounted) {
          setJobs(response.data.jobs)
          setLoading(false)
        }
      } catch (err) {
        console.error('Failed to fetch jobs:', err)
        if (mounted) setLoading(false)
      }
    }

    fetchJobs()
    const interval = setInterval(fetchJobs, 3000)
    return () => { mounted = false; clearInterval(interval) }
  }, [user, authLoading])

  const handleDelete = async (jobId) => {
    if (!confirm('Are you sure you want to delete this job?')) return

    try {
      await axios.delete(`/api/jobs/${jobId}`)
      setJobs(jobs.filter(j => j.job_id !== jobId))
    } catch (err) {
      alert('Failed to delete job')
    }
  }

  const getStatusIcon = (status) => {
    switch (status) {
      case 'completed':
        return <CheckCircle size={20} className="status-icon success" />
      case 'failed':
        return <XCircle size={20} className="status-icon error" />
      case 'running':
        return <Loader size={20} className="status-icon running" />
      default:
        return <Clock size={20} className="status-icon pending" />
    }
  }

  const getStatusClass = (status) => {
    switch (status) {
      case 'completed': return 'status-success'
      case 'failed': return 'status-error'
      default: return 'status-running'
    }
  }

  /* ── Loading ──────────────────────────────────────────────── */
  if (authLoading || loading) {
    return (
      <motion.div
        className="jobs-page"
        variants={PAGE_TRANSITION}
        initial="initial"
        animate="animate"
        exit="exit"
      >
        <motion.div
          className="card text-center"
          variants={FADE_IN}
          initial="initial"
          animate="animate"
        >
          <div className="spinner"></div>
          <p>Loading jobs...</p>
        </motion.div>
      </motion.div>
    )
  }

  /* ── Anonymous user ───────────────────────────────────────── */
  if (!user) {
    return (
      <motion.div
        className="jobs-page"
        variants={PAGE_TRANSITION}
        initial="initial"
        animate="animate"
        exit="exit"
      >
        <div className="page-header">
          <h1>Analysis Jobs</h1>
          <p>View and manage your analysis history</p>
        </div>
        <motion.div
          className="card anon-prompt"
          variants={SLIDE_UP}
          initial="initial"
          animate="animate"
        >
          <div className="anon-prompt-icon">🔒</div>
          <h2>Sign in to see your jobs</h2>
          <p>
            Create an account to save your analysis history and access it from anywhere.
            You can still run analyses anonymously — results are accessible by URL.
          </p>
          <div className="anon-prompt-actions">
            <Link to="/login" className="btn btn-primary">
              <LogIn size={18} />
              Sign In
            </Link>
            <Link to="/register" className="btn btn-secondary">
              <UserPlus size={18} />
              Create Account
            </Link>
          </div>
        </motion.div>
      </motion.div>
    )
  }

  /* ── Main render ──────────────────────────────────────────── */
  return (
    <motion.div
      className="jobs-page"
      variants={PAGE_TRANSITION}
      initial="initial"
      animate="animate"
      exit="exit"
    >
      <div className="page-header">
        <h1>Analysis Jobs</h1>
        <p>View and manage your analysis jobs</p>
      </div>

      {jobs.length === 0 ? (
        <motion.div
          className="card text-center"
          variants={SLIDE_UP}
          initial="initial"
          animate="animate"
        >
          <p className="empty-state">No analysis jobs yet</p>
          <button className="btn btn-primary" onClick={() => navigate('/analyze')}>
            Start New Analysis
          </button>
        </motion.div>
      ) : (
        <motion.div
          className="jobs-list"
          variants={STAGGER_CONTAINER}
          initial="initial"
          animate="animate"
        >
          <AnimatePresence>
            {jobs.map(job => (
              <motion.div
                key={job.job_id}
                className="job-card card"
                variants={STAGGER_ITEM}
                exit={{ opacity: 0, x: -24, transition: { duration: 0.18 } }}
                layout
              >
                <div className="job-header">
                  <div className="job-status">
                    {getStatusIcon(job.status)}
                    <div>
                      <h3>{job.repo_url || 'Uploaded Files'}</h3>
                      <p className="job-meta">
                        Created: {new Date(job.created_at).toLocaleString()}
                      </p>
                    </div>
                  </div>
                  <span className={`status-badge ${getStatusClass(job.status)}`}>
                    {job.status.toUpperCase()}
                  </span>
                </div>

                {job.status === 'running' && (
                  <div>
                    <p className="current-step">{job.current_step}</p>
                    <div className="progress-bar">
                      <div className="progress-fill" style={{ width: `${job.progress}%` }}></div>
                    </div>
                    <p className="progress-text">{job.progress}% Complete</p>
                  </div>
                )}

                {job.status === 'completed' && job.results && (
                  <div className="job-results">
                    <div className="results-summary">
                      <span>Total Issues: <strong>{job.results.total_issues}</strong></span>
                      <span className="result-critical">Critical: {job.results.critical}</span>
                      <span className="result-high">High: {job.results.high}</span>
                      <span className="result-medium">Medium: {job.results.medium}</span>
                      <span className="result-low">Low: {job.results.low}</span>
                    </div>
                  </div>
                )}

                {job.status === 'failed' && (
                  <div className="alert alert-error">
                    <XCircle size={18} />
                    {job.error || 'Analysis failed'}
                  </div>
                )}

                <div className="job-actions">
                  {job.status === 'completed' && (
                    <button
                      className="btn btn-primary"
                      onClick={() => navigate(`/results/${job.job_id}`)}
                    >
                      <Eye size={18} />
                      View Results
                    </button>
                  )}
                  <button
                    className="btn btn-danger"
                    onClick={() => handleDelete(job.job_id)}
                  >
                    <Trash2 size={18} />
                    Delete
                  </button>
                </div>
              </motion.div>
            ))}
          </AnimatePresence>
        </motion.div>
      )}
    </motion.div>
  )
}

export default JobsPage

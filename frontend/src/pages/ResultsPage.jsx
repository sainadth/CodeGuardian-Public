import React, { useState, useEffect } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { CheckCircle, XCircle, Clock, AlertTriangle, TrendingUp, Shield, Download } from 'lucide-react'
import axios from 'axios'

function ResultsPage() {
  const { jobId } = useParams()
  const navigate = useNavigate()
  const [job, setJob] = useState(null)
  const [results, setResults] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [selectedSeverity, setSelectedSeverity] = useState('all')
  const [pollInterval, setPollInterval] = useState(null)
  const [downloadingPDF, setDownloadingPDF] = useState(false)

  useEffect(() => {
    // Start polling
    const interval = setInterval(fetchJobStatus, 2000)
    setPollInterval(interval)
    fetchJobStatus()

    // Cleanup on unmount
    return () => {
      if (interval) clearInterval(interval)
    }
  }, [jobId])

  const fetchJobStatus = async () => {
    try {
      const response = await axios.get(`/api/jobs/${jobId}`)
      setJob(response.data)

      if (response.data.status === 'completed') {
        // Stop polling when completed
        if (pollInterval) {
          clearInterval(pollInterval)
          setPollInterval(null)
        }
        fetchResults()
        setLoading(false)
      } else if (response.data.status === 'failed') {
        // Stop polling when failed
        if (pollInterval) {
          clearInterval(pollInterval)
          setPollInterval(null)
        }
        setError(response.data.error || 'Analysis failed')
        setLoading(false)
      }
    } catch (err) {
      setError('Failed to fetch job status')
      setLoading(false)
      // Stop polling on error
      if (pollInterval) {
        clearInterval(pollInterval)
        setPollInterval(null)
      }
    }
  }

  const fetchResults = async () => {
    try {
      const response = await axios.get(`/api/report/${jobId}`)
      setResults(response.data)
    } catch (err) {
      console.error('Failed to fetch results:', err)
    }
  }

  const downloadPDFReport = async () => {
    try {
      setDownloadingPDF(true)
      const response = await axios.get(
        `http://localhost:8000/api/report/${jobId}/pdf`,
        { responseType: 'blob' }
      )
      
      // Create blob URL and trigger download
      const url = window.URL.createObjectURL(new Blob([response.data]))
      const link = document.createElement('a')
      link.href = url
      link.setAttribute('download', `codeguardian_report_${jobId}.pdf`)
      document.body.appendChild(link)
      link.click()
      link.remove()
      window.URL.revokeObjectURL(url)
    } catch (err) {
      console.error('PDF download failed:', err)
      alert('Failed to download PDF report. Please try again.')
    } finally {
      setDownloadingPDF(false)
    }
  }

  const getSeverityIcon = (severity) => {
    switch (severity) {
      case 'CRITICAL': return <AlertTriangle size={20} />
      case 'HIGH': return <AlertTriangle size={20} />
      case 'MEDIUM': return <TrendingUp size={20} />
      case 'LOW': return <Shield size={20} />
      default: return null
    }
  }

  const filteredIssues = results?.issues?.filter(issue => 
    selectedSeverity === 'all' || issue.severity === selectedSeverity
  ) || []

  if (loading && !job) {
    return (
      <div className="results-page">
        <div className="card text-center">
          <div className="spinner"></div>
          <p>Loading analysis...</p>
        </div>
      </div>
    )
  }

  if (error) {
    return (
      <div className="results-page">
        <div className="card">
          <div className="alert alert-error">
            <XCircle size={24} />
            <div>
              <h3>Analysis Failed</h3>
              <p>{error}</p>
            </div>
          </div>
          <button className="btn btn-primary" onClick={() => navigate('/analyze')}>
            Start New Analysis
          </button>
        </div>
      </div>
    )
  }

  return (
    <div className="results-page">
      <div className="page-header">
        <h1>Analysis Results</h1>
        <p>Job ID: {jobId}</p>
      </div>

      {job && job.status !== 'completed' && (
        <div className="card">
          <div className="status-indicator">
            <Clock size={32} className="status-icon running" />
            <div>
              <h3>Analysis in Progress</h3>
              <p>{job.current_step}</p>
            </div>
          </div>
          <div className="progress-bar">
            <div className="progress-fill" style={{ width: `${job.progress}%` }}></div>
          </div>
          <p className="text-center">{job.progress}% Complete</p>
        </div>
      )}

      {job && job.status === 'completed' && job.results && (
        <>
          {/* Summary Cards */}
          <div className="stats-grid">
            <div className="stat-card stat-total">
              <div className="stat-icon-wrapper">
                <AlertTriangle className="stat-icon" size={36} />
              </div>
              <div className="stat-details">
                <div className="stat-number">{job.results.total_issues}</div>
                <div className="stat-label">Total Issues</div>
              </div>
            </div>

            <div className="stat-card stat-critical">
              <div className="stat-icon-wrapper">
                <XCircle className="stat-icon" size={36} />
              </div>
              <div className="stat-details">
                <div className="stat-number">{job.results.critical}</div>
                <div className="stat-label">Critical</div>
              </div>
            </div>

            <div className="stat-card stat-high">
              <div className="stat-icon-wrapper">
                <AlertTriangle className="stat-icon" size={36} />
              </div>
              <div className="stat-details">
                <div className="stat-number">{job.results.high}</div>
                <div className="stat-label">High</div>
              </div>
            </div>

            <div className="stat-card stat-medium">
              <div className="stat-icon-wrapper">
                <TrendingUp className="stat-icon" size={36} />
              </div>
              <div className="stat-details">
                <div className="stat-number">{job.results.medium}</div>
                <div className="stat-label">Medium</div>
              </div>
            </div>

            <div className="stat-card stat-low">
              <div className="stat-icon-wrapper">
                <CheckCircle className="stat-icon" size={36} />
              </div>
              <div className="stat-details">
                <div className="stat-number">{job.results.low}</div>
                <div className="stat-label">Low</div>
              </div>
            </div>
          </div>

          <div className="card">
            <div className="filter-bar">
              <h3>Issues Found</h3>
              <div className="action-buttons">
                <button 
                  className="btn btn-secondary"
                  onClick={downloadPDFReport}
                  disabled={downloadingPDF}
                >
                  <Download size={18} />
                  {downloadingPDF ? 'Generating PDF...' : 'Download PDF Report'}
                </button>
              </div>
            </div>
            
            <div className="severity-filters" style={{ marginTop: '1rem' }}>
              <button 
                  className={`filter-btn ${selectedSeverity === 'all' ? 'active' : ''}`}
                  onClick={() => setSelectedSeverity('all')}
                >
                  All ({job.results.total_issues})
                </button>
                <button 
                  className={`filter-btn ${selectedSeverity === 'CRITICAL' ? 'active' : ''}`}
                  onClick={() => setSelectedSeverity('CRITICAL')}
                >
                  Critical ({job.results.critical})
                </button>
                <button 
                  className={`filter-btn ${selectedSeverity === 'HIGH' ? 'active' : ''}`}
                  onClick={() => setSelectedSeverity('HIGH')}
                >
                  High ({job.results.high})
                </button>
                <button 
                  className={`filter-btn ${selectedSeverity === 'MEDIUM' ? 'active' : ''}`}
                  onClick={() => setSelectedSeverity('MEDIUM')}
                >
                  Medium ({job.results.medium})
                </button>
                <button 
                  className={`filter-btn ${selectedSeverity === 'LOW' ? 'active' : ''}`}
                  onClick={() => setSelectedSeverity('LOW')}
                >
                  Low ({job.results.low})
                </button>
              </div>
            </div>

            <div className="issues-list">
              {filteredIssues.length === 0 ? (
                <div className="no-issues-found">
                  <CheckCircle size={64} className="success-icon" />
                  <h3>{job.results.total_issues === 0 ? '🎉 Excellent! No issues found!' : 'No issues found for this severity level'}</h3>
                  <p>{job.results.total_issues === 0 ? 'Your code looks great! All security, quality, and performance checks passed.' : 'Try selecting a different severity filter to see other issues.'}</p>
                </div>
              ) : (
                filteredIssues.map((issue, idx) => (
                  <div key={idx} className="issue-card">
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
                      {issue.file && <span className="issue-location">{issue.file}:{issue.line}</span>}
                    </div>

                    <p className="issue-description">{issue.description}</p>

                    {issue.code_snippet && (
                      <pre className="code-snippet">
                        <code>{issue.code_snippet}</code>
                      </pre>
                    )}

                    {issue.recommendation && (
                      <div className="issue-recommendation">
                        <strong>💡 Recommendation:</strong>
                        <p>{issue.recommendation}</p>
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
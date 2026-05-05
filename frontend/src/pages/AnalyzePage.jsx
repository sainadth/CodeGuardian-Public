import React, { useState } from 'react'
import { useNavigate, Link } from 'react-router-dom'
import { Github, Upload, Play, AlertCircle, Key, Sparkles, Globe, FolderGit2, Info } from 'lucide-react'
import axios from 'axios'
import { motion, AnimatePresence } from 'framer-motion'
import { PAGE_TRANSITION, SLIDE_UP, FADE_IN } from '../lib/motionVariants'
import { useAuth } from '../contexts/AuthContext'

function AnalyzePage() {
  const navigate = useNavigate()
  const { user } = useAuth()
  const [activeTab, setActiveTab] = useState('github')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const [githubUrl, setGithubUrl] = useState('')
  const [apiKey, setApiKey] = useState('')
  const [files, setFiles] = useState([])

  const handleGithubAnalysis = async (e) => {
    e.preventDefault()
    setError('')
    setLoading(true)

    try {
      const response = await axios.post('/api/analyze/github', {
        repo_url: githubUrl,
        groq_api_key: apiKey || undefined
      })

      navigate(`/results/${response.data.job_id}`)
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to start analysis')
    } finally {
      setLoading(false)
    }
  }

  const handleFileUpload = async (e) => {
    e.preventDefault()
    setError('')
    setLoading(true)

    try {
      const formData = new FormData()
      for (let file of files) {
        formData.append('files', file)
      }
      if (apiKey) {
        formData.append('groq_api_key', apiKey)
      }

      const response = await axios.post('/api/analyze/upload', formData, {
        headers: {
          'Content-Type': 'multipart/form-data'
        }
      })

      navigate(`/results/${response.data.job_id}`)
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to start analysis')
    } finally {
      setLoading(false)
    }
  }

  return (
    <motion.div
      className="analyze-page"
      variants={PAGE_TRANSITION}
      initial="initial"
      animate="animate"
      exit="exit"
    >
      <div className="page-header">
        <h1>Start Code Analysis</h1>
        <p>Choose how you want to analyze your code</p>
      </div>

      {/* Anonymous user notice — animates in/out */}
      <AnimatePresence>
        {!user && (
          <motion.div
            key="anon-alert"
            className="alert alert-info"
            style={{ marginBottom: '1.5rem' }}
            variants={SLIDE_UP}
            initial="initial"
            animate="animate"
            exit="exit"
          >
            <Info size={18} style={{ flexShrink: 0 }} />
            <span>
              <strong>Running anonymously.</strong> Results are accessible by URL but won't appear in your history.{' '}
              <Link to="/login" style={{ color: 'var(--info)', textDecoration: 'underline' }}>Sign in</Link> or{' '}
              <Link to="/register" style={{ color: 'var(--info)', textDecoration: 'underline' }}>create an account</Link> to save history.
            </span>
          </motion.div>
        )}
      </AnimatePresence>

      <motion.div className="card" variants={SLIDE_UP} initial="initial" animate="animate">
        <div className="tabs">
          <button
            className={`tab ${activeTab === 'github' ? 'active' : ''}`}
            onClick={() => setActiveTab('github')}
          >
            <FolderGit2 size={20} />
            GitHub Repository
          </button>
          <button
            className={`tab ${activeTab === 'upload' ? 'active' : ''}`}
            onClick={() => setActiveTab('upload')}
          >
            <Upload size={20} />
            Upload Files
          </button>
        </div>

        {/* Error alert — animates in when error is set */}
        <AnimatePresence>
          {error && (
            <motion.div
              key="error-alert"
              className="alert alert-error"
              variants={FADE_IN}
              initial="initial"
              animate="animate"
              exit="exit"
            >
              <AlertCircle size={20} />
              {error}
            </motion.div>
          )}
        </AnimatePresence>

        {/* Tab forms — crossfade on tab switch */}
        <AnimatePresence mode="wait">
          {activeTab === 'github' && (
            <motion.form
              key="github"
              onSubmit={handleGithubAnalysis}
              className="analysis-form"
              variants={FADE_IN}
              initial="initial"
              animate="animate"
              exit="exit"
            >
              <div className="form-group">
                <label className="form-label">
                  <Github size={18} />
                  GitHub Repository URL
                </label>
                <input
                  type="url"
                  className="form-input"
                  placeholder="https://github.com/username/repository"
                  value={githubUrl}
                  onChange={(e) => setGithubUrl(e.target.value)}
                  required
                />
                <small className="form-hint">
                  Enter the full URL of the GitHub repository you want to analyze
                </small>
              </div>

              <div className="form-group">
                <label className="form-label">
                  <Key size={18} />
                  Groq API Key (Optional)
                </label>
                <input
                  type="password"
                  className="form-input"
                  placeholder="Leave empty to use server default"
                  value={apiKey}
                  onChange={(e) => setApiKey(e.target.value)}
                />
                <small className="form-hint">
                  Get a free API key from <a href="https://console.groq.com/keys" target="_blank" rel="noopener noreferrer">console.groq.com</a>
                </small>
              </div>

              <button type="submit" className="btn btn-primary" disabled={loading}>
                {loading ? (
                  <>
                    <div className="spinner-small"></div>
                    Starting Analysis...
                  </>
                ) : (
                  <>
                    <Play size={20} />
                    Analyze Repository
                  </>
                )}
              </button>
            </motion.form>
          )}

          {activeTab === 'upload' && (
            <motion.form
              key="upload"
              onSubmit={handleFileUpload}
              className="analysis-form"
              variants={FADE_IN}
              initial="initial"
              animate="animate"
              exit="exit"
            >
              <div className="form-group">
                <label className="form-label">
                  <Upload size={18} />
                  Upload Code Files
                </label>
                <div className="file-upload">
                  <input
                    type="file"
                    multiple
                    accept=".py,.js,.jsx,.ts,.tsx,.java,.go,.rs,.c,.cpp,.cs,.rb,.php,.kt,.swift,.scala,.sh"
                    onChange={(e) => setFiles([...e.target.files])}
                    required
                  />
                  {files.length > 0 && (
                    <div className="file-list">
                      <p>{files.length} file(s) selected:</p>
                      <ul>
                        {Array.from(files).map((file, idx) => (
                          <li key={idx}>{file.name}</li>
                        ))}
                      </ul>
                    </div>
                  )}
                </div>
              </div>

              <div className="form-group">
                <label className="form-label">
                  <Key size={18} />
                  Groq API Key (Optional)
                </label>
                <input
                  type="password"
                  className="form-input"
                  placeholder="Leave empty to use server default"
                  value={apiKey}
                  onChange={(e) => setApiKey(e.target.value)}
                />
              </div>

              <button type="submit" className="btn btn-primary" disabled={loading || files.length === 0}>
                {loading ? (
                  <>
                    <div className="spinner-small"></div>
                    Uploading...
                  </>
                ) : (
                  <>
                    <Play size={20} />
                    Analyze Files
                  </>
                )}
              </button>
            </motion.form>
          )}
        </AnimatePresence>
      </motion.div>
    </motion.div>
  )
}

export default AnalyzePage

import React, { useState } from 'react'
import { User, Key, Copy, Trash2, RefreshCw, CheckCircle, AlertCircle, Loader } from 'lucide-react'
import axios from 'axios'
import { useAuth } from '../contexts/AuthContext'

export default function ProfilePage() {
  const { user, refreshUser } = useAuth()
  const [apiKey, setApiKey] = useState(null)
  const [apiKeyLoading, setApiKeyLoading] = useState(false)
  const [apiKeyError, setApiKeyError] = useState('')
  const [copied, setCopied] = useState(false)

  const generateApiKey = async () => {
    setApiKeyLoading(true)
    setApiKeyError('')
    try {
      const res = await axios.post('/api/auth/api-key')
      setApiKey(res.data.api_key)
      await refreshUser()
    } catch (err) {
      setApiKeyError(err.response?.data?.detail || 'Failed to generate API key')
    } finally {
      setApiKeyLoading(false)
    }
  }

  const revokeApiKey = async () => {
    if (!confirm('Revoke your API key? Any CI/CD pipelines using it will stop working.')) return
    setApiKeyLoading(true)
    setApiKeyError('')
    try {
      await axios.delete('/api/auth/api-key')
      setApiKey(null)
      await refreshUser()
    } catch (err) {
      setApiKeyError(err.response?.data?.detail || 'Failed to revoke API key')
    } finally {
      setApiKeyLoading(false)
    }
  }

  const copyKey = () => {
    if (!apiKey) return
    navigator.clipboard.writeText(apiKey)
    setCopied(true)
    setTimeout(() => setCopied(false), 2000)
  }

  if (!user) return null

  return (
    <div className="profile-page">
      <div className="page-header">
        <h1>Profile</h1>
        <p>Manage your account and API access</p>
      </div>

      {/* User info card */}
      <div className="card profile-card">
        <div className="profile-avatar">
          <User size={40} />
        </div>
        <div className="profile-info">
          <h2>{user.username}</h2>
          <p className="profile-email">{user.email}</p>
          <p className="profile-joined">
            Member since {new Date(user.created_at).toLocaleDateString()}
          </p>
        </div>
      </div>

      {/* API key card */}
      <div className="card">
        <div className="card-header">
          <Key size={20} />
          <h3>API Key</h3>
        </div>
        <p className="card-description">
          Use your API key with the <code>X-Api-Key</code> header to authenticate CI/CD pipelines.
        </p>

        {apiKeyError && (
          <div className="alert alert-error">
            <AlertCircle size={16} />
            {apiKeyError}
          </div>
        )}

        {apiKey ? (
          <div className="api-key-display">
            <code className="api-key-value">{apiKey}</code>
            <button className="btn btn-icon" onClick={copyKey} title="Copy">
              {copied ? <CheckCircle size={16} className="success" /> : <Copy size={16} />}
            </button>
          </div>
        ) : (
          <p className="text-muted">
            {user.has_api_key
              ? 'Your API key is hidden for security. Generate a new one to replace it.'
              : 'No API key yet.'}
          </p>
        )}

        <div className="api-key-actions">
          <button
            className="btn btn-primary"
            onClick={generateApiKey}
            disabled={apiKeyLoading}
          >
            {apiKeyLoading ? (
              <Loader size={16} className="spin" />
            ) : (
              <RefreshCw size={16} />
            )}
            {user.has_api_key ? 'Regenerate Key' : 'Generate Key'}
          </button>

          {user.has_api_key && (
            <button
              className="btn btn-danger"
              onClick={revokeApiKey}
              disabled={apiKeyLoading}
            >
              <Trash2 size={16} />
              Revoke Key
            </button>
          )}
        </div>

        {apiKey && (
          <div className="alert alert-warning" style={{ marginTop: '1rem' }}>
            <AlertCircle size={16} />
            Save this key now — it will not be shown again.
          </div>
        )}
      </div>

      {/* CI/CD usage example */}
      <div className="card">
        <div className="card-header">
          <h3>CI/CD Usage</h3>
        </div>
        <p className="card-description">Trigger analysis from your pipeline:</p>
        <pre className="code-snippet"><code>{`curl -X POST https://your-domain/api/analyze/github \\
  -H "Content-Type: application/json" \\
  -H "X-Api-Key: YOUR_API_KEY" \\
  -d '{"repo_url": "https://github.com/owner/repo"}'`}</code></pre>
      </div>
    </div>
  )
}

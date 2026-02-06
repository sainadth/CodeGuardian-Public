import React from 'react'
import { useNavigate } from 'react-router-dom'
import { Shield, Zap, Eye, Lock, TrendingUp, FileCode } from 'lucide-react'

function HomePage() {
  const navigate = useNavigate()

  return (
    <div className="home-page">
      <div className="hero">
        <div className="hero-content">
          <h1 className="hero-title">
            <Shield size={48} className="hero-icon" />
            CodeGuardian
          </h1>
          <p className="hero-subtitle">
            Multi-Agent AI-Powered Code Review & Security Analysis
          </p>
          <p className="hero-description">
            Revolutionary system that coordinates specialist AI agents to provide comprehensive
            code analysis with security, performance, quality, and testing insights.
          </p>
          <button className="btn btn-primary btn-lg" onClick={() => navigate('/analyze')}>
            Start Analysis
          </button>
        </div>
      </div>

      <div className="features">
        <h2 className="section-title">Powered by Specialized AI Agents</h2>
        <div className="features-grid">
          <div className="feature-card">
            <div className="feature-icon security">
              <Lock size={32} />
            </div>
            <h3>Security Agent</h3>
            <p>Detects vulnerabilities, injection flaws, and insecure patterns using Bandit and Semgrep</p>
          </div>

          <div className="feature-card">
            <div className="feature-icon quality">
              <Eye size={32} />
            </div>
            <h3>Quality Agent</h3>
            <p>Analyzes code quality, complexity, and maintainability using Pylint and Radon</p>
          </div>

          <div className="feature-card">
            <div className="feature-icon performance">
              <TrendingUp size={32} />
            </div>
            <h3>Performance Agent</h3>
            <p>Identifies performance bottlenecks and optimization opportunities</p>
          </div>

          <div className="feature-card">
            <div className="feature-icon coverage">
              <FileCode size={32} />
            </div>
            <h3>Coverage Agent</h3>
            <p>Evaluates test coverage and suggests critical testing areas</p>
          </div>
        </div>
      </div>

      <div className="cta-section">
        <div className="card">
          <h2>Ready to Secure Your Code?</h2>
          <p>Get started with CodeGuardian's multi-agent analysis in seconds</p>
          <div className="cta-buttons">
            <button className="btn btn-primary" onClick={() => navigate('/analyze')}>
              <Zap size={20} />
              Analyze Repository
            </button>
          </div>
        </div>
      </div>
    </div>
  )
}

export default HomePage

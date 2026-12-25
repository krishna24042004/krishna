import { useState } from 'react'
import { motion } from 'framer-motion'
import { ScanLine, ShieldCheck, TriangleAlert, OctagonAlert } from 'lucide-react'
import { api } from '../api'
import { notifyScanCompleted } from '../preferences'

export default function ScannerPage() {
  const [url, setUrl] = useState('')
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState(null)
  const [error, setError] = useState('')

  const submit = async (event) => {
    event.preventDefault()
    setLoading(true)
    setError('')
    setResult(null)
    try {
      const response = await api.post('/api/scan', { url })
      setResult(response.data)
      notifyScanCompleted(response.data)
    } catch (requestError) {
      setError(requestError.response?.data?.message || 'The scan could not be completed.')
    } finally {
      setLoading(false)
    }
  }

  const icon = result?.classification === 'phishing'
    ? OctagonAlert
    : result?.classification === 'suspicious'
      ? TriangleAlert
      : ShieldCheck
  const ResultIcon = icon

  return (
    <div className="page">
      <div className="page-heading">
        <div>
          <p className="eyebrow">URL INTELLIGENCE</p>
          <h1>Analyse a website</h1>
        </div>
      </div>

      <form className="scanner-form" onSubmit={submit}>
        <ScanLine size={20} />
        <input
          value={url}
          onChange={(event) => setUrl(event.target.value)}
          placeholder="https://example.com"
          aria-label="Website URL"
          required
        />
        <button className="button button--primary" disabled={loading}>
          {loading ? 'Scanning...' : 'Scan website'}
        </button>
      </form>

      {loading && (
        <div className="scan-progress">
          <div className="scan-line" />
          <span>Validating URL and analysing extracted features</span>
        </div>
      )}
      {error && <p className="form-error">{error}</p>}

      {result && (
        <motion.section
          className={`result-card result-card--${result.classification}`}
          initial={{ opacity: 0, y: 16 }}
          animate={{ opacity: 1, y: 0 }}
        >
          <div className="result-icon"><ResultIcon size={28} /></div>
          <div className="result-summary">
            <p>Prediction advisory</p>
            <h2>{result.classification}</h2>
            <strong>{result.risk_score}/100 risk score</strong>
          </div>
          <div className="feature-list">
            {Object.entries(result.features)
              .filter(([name]) => ['https_enabled', 'url_length', 'subdomain_count', 'url_shortener', 'suspicious_keyword_count'].includes(name))
              .map(([name, value]) => (
                <div key={name}>
                  <span>{name.replaceAll('_', ' ')}</span>
                  <strong>{Array.isArray(value) ? value.join(', ') || 'None' : String(value)}</strong>
                </div>
              ))}
          </div>
          <div className="recommendations">
            <h3>Recommended actions</h3>
            {result.recommendations.map((item) => <p key={item}>{item}</p>)}
          </div>
        </motion.section>
      )}
    </div>
  )
}

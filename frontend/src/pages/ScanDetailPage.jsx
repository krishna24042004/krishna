import { useEffect, useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import { motion } from 'framer-motion'
import {
  ArrowLeft,
  ArrowUpRight,
  CircleAlert,
  ExternalLink,
  ShieldCheck,
  TriangleAlert,
} from 'lucide-react'
import { api } from '../api'

const recommendations = {
  safe: [
    'No severe URL indicators were detected, but this remains a machine-learning advisory.',
    'Confirm the domain identity before entering credentials or financial information.',
  ],
  suspicious: [
    'Do not enter passwords or financial details until the domain is verified.',
    'Check the domain through the organization’s official website.',
  ],
  phishing: [
    'Avoid opening or interacting with this URL.',
    'Do not enter credentials or install files.',
    'Report the URL to your organization or security provider.',
  ],
}

const classificationCopy = {
  safe: {
    title: 'No major URL risk signals',
    description: 'The model found a lower URL-based phishing score. This is not a guarantee that the website is safe.',
    Icon: ShieldCheck,
  },
  suspicious: {
    title: 'Suspicious URL pattern',
    description: 'The score falls in the intermediate review band. Verify the domain before interacting.',
    Icon: TriangleAlert,
  },
  phishing: {
    title: 'High-risk phishing advisory',
    description: 'The URL pattern crossed the model’s phishing threshold. Avoid interacting with this link.',
    Icon: CircleAlert,
  },
}

function RiskGauge({ score, classification }) {
  const circumference = 2 * Math.PI * 43
  const safeScore = Math.max(0, Math.min(100, Number(score) || 0))
  const offset = circumference * (1 - safeScore / 100)

  return (
    <div className={`analysis-gauge analysis-gauge--${classification}`} role="img" aria-label={`Risk score ${safeScore} out of 100`}>
      <svg viewBox="0 0 100 100" aria-hidden="true">
        <circle className="analysis-gauge-track" cx="50" cy="50" r="43" />
        <circle
          className="analysis-gauge-value"
          cx="50"
          cy="50"
          r="43"
          strokeDasharray={circumference}
          strokeDashoffset={offset}
        />
      </svg>
      <div>
        <strong>{safeScore}</strong>
        <span>risk / 100</span>
      </div>
    </div>
  )
}

function formatValue(value) {
  if (Array.isArray(value)) return value.length ? value.join(', ') : 'None'
  if (value === null || value === undefined || value === '') return 'Not available'
  if (typeof value === 'number' && !Number.isInteger(value)) return value.toFixed(3)
  return String(value)
}

export default function ScanDetailPage() {
  const { id } = useParams()
  const [result, setResult] = useState({ scanId: null, scan: null, error: '' })
  const loading = result.scanId !== id
  const scan = loading ? null : result.scan
  const error = loading ? '' : result.error

  useEffect(() => {
    let active = true
    api.get(`/api/scan/${id}`)
      .then(({ data }) => {
        if (active) setResult({ scanId: id, scan: data, error: '' })
      })
      .catch((requestError) => {
        if (active) {
          setResult({
            scanId: id,
            scan: null,
            error: requestError.response?.data?.message || 'Could not load scan details.',
          })
        }
      })

    return () => {
      active = false
    }
  }, [id])

  if (loading) {
    return (
      <div className="analysis-page">
        <section className="analysis-loading" role="status">Loading saved scan evidence…</section>
      </div>
    )
  }

  if (error || !scan) {
    return (
      <div className="analysis-page">
        <Link className="analysis-back" to="/history"><ArrowLeft size={15} /> Scan history</Link>
        <div className="dashboard-error" role="alert">{error || 'Scan not found.'}</div>
      </div>
    )
  }

  const classification = classificationCopy[scan.classification] || classificationCopy.suspicious
  const { Icon } = classification
  const indicators = scan.explanations || []
  const features = Object.entries(scan.features || {})
  const actions = recommendations[scan.classification] || recommendations.suspicious

  return (
    <div className="analysis-page">
      <div className="analysis-page-heading">
        <Link className="analysis-back" to="/history"><ArrowLeft size={15} /> Scan history</Link>
        <div className="analysis-heading-actions">
          <span>SCAN {String(scan.scan_id).padStart(6, '0')}</span>
          <Link to="/reports">Reports <ArrowUpRight size={14} /></Link>
        </div>
      </div>

      <motion.section
        className={`analysis-verdict analysis-verdict--${scan.classification}`}
        initial={{ opacity: 0, y: 10 }}
        animate={{ opacity: 1, y: 0 }}
      >
        <div className="analysis-verdict-copy">
          <span className="analysis-verdict-tag"><Icon size={14} /> URL-ONLY MODEL ADVISORY</span>
          <h1>{classification.title}</h1>
          <p>{classification.description}</p>
          <div className="analysis-target">
            <ExternalLink size={15} />
            <span>{scan.url}</span>
          </div>
        </div>
        <RiskGauge score={scan.risk_score} classification={scan.classification} />
      </motion.section>

      <div className="analysis-summary-strip">
        <div><span>Model confidence</span><strong>{(Number(scan.model_confidence) * 100).toFixed(1)}%</strong></div>
        <div><span>Saved at</span><strong>{new Date(scan.created_at).toLocaleString()}</strong></div>
        <div><span>Scan status</span><strong className="analysis-status">{scan.status}</strong></div>
        <div><span>Signals recorded</span><strong>{features.length}</strong></div>
      </div>

      <div className="analysis-content-grid">
        <section className="analysis-panel analysis-evidence">
          <div className="analysis-section-heading">
            <div><span>WHAT THE MODEL SAW</span><h2>URL evidence</h2></div>
            <span className="analysis-count">{indicators.length} indicators</span>
          </div>
          {indicators.length ? (
            <ul className="analysis-indicator-list">
              {indicators.map((item) => (
                <li key={item.explanation}>
                  <span className={`analysis-indicator-icon analysis-indicator-icon--${scan.classification}`}>
                    <TriangleAlert size={15} />
                  </span>
                  <span>{item.explanation}</span>
                </li>
              ))}
            </ul>
          ) : (
            <div className="analysis-empty-evidence">
              <ShieldCheck size={19} />
              <p>No explicit URL indicators were recorded for this scan. The model advisory still depends on the combined feature pattern.</p>
            </div>
          )}
        </section>

        <section className="analysis-panel analysis-actions">
          <div className="analysis-section-heading">
            <div><span>WHAT TO DO NEXT</span><h2>Recommended actions</h2></div>
          </div>
          <ul>
            {actions.map((action) => <li key={action}>{action}</li>)}
          </ul>
          <p className="analysis-disclaimer">No website content was fetched. This assessment cannot verify the page, its owner, or its current behavior.</p>
        </section>
      </div>

      <details className="analysis-panel analysis-features">
        <summary>
          <span><span className="analysis-section-overline">TECHNICAL DETAILS</span><strong>Extracted URL features</strong></span>
          <span className="analysis-count">{features.length} values</span>
        </summary>
        {features.length ? (
          <div className="analysis-feature-grid">
            {features.map(([name, value]) => (
              <div key={name}>
                <span>{name.replaceAll('_', ' ')}</span>
                <strong>{formatValue(value)}</strong>
              </div>
            ))}
          </div>
        ) : (
          <p className="analysis-disclaimer">No feature values were saved for this scan.</p>
        )}
      </details>
    </div>
  )
}

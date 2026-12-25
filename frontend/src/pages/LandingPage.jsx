import { useState } from 'react'
import { Link } from 'react-router-dom'
import { motion } from 'framer-motion'
import {
  ArrowRight,
  Binary,
  Braces,
  Database,
  LockKeyhole,
  ScanLine,
  Server,
  ShieldCheck,
} from 'lucide-react'
import { api } from '../api'
import { isAuthenticated } from '../auth'
import Brand from '../components/Brand'

const sampleUrl = 'https://secure-login.example.com/verify-account'

function ShieldVisualization() {
  return (
    <div className="hero-visual-v2" aria-label="Illustration of URL signals protected by a shield">
      <div className="hero-grid-plane" />
      <div className="hero-orbit hero-orbit--outer" />
      <div className="hero-orbit hero-orbit--inner" />
      <svg className="hero-shield-art" viewBox="0 0 440 420" role="img" aria-labelledby="shield-title">
        <title id="shield-title">A shield inside a faceted security field</title>
        <defs>
          <linearGradient id="shieldTop" x1="0" x2="1" y1="0" y2="1">
            <stop offset="0" stopColor="#f0ed4b" stopOpacity=".62" />
            <stop offset="1" stopColor="#49ddc8" stopOpacity=".3" />
          </linearGradient>
          <linearGradient id="shieldLeft" x1="0" x2="1" y1="0" y2="1">
            <stop offset="0" stopColor="#65e8f4" stopOpacity=".52" />
            <stop offset="1" stopColor="#168d7d" stopOpacity=".22" />
          </linearGradient>
          <linearGradient id="shieldRight" x1="0" x2="1" y1="0" y2="1">
            <stop offset="0" stopColor="#49ddc8" stopOpacity=".5" />
            <stop offset="1" stopColor="#27c87a" stopOpacity=".22" />
          </linearGradient>
          <filter id="shieldGlow" x="-80%" y="-80%" width="260%" height="260%">
            <feGaussianBlur stdDeviation="11" result="blur" />
            <feMerge><feMergeNode in="blur" /><feMergeNode in="SourceGraphic" /></feMerge>
          </filter>
        </defs>
        <g className="hero-cube" filter="url(#shieldGlow)">
          <path d="M220 54 350 126 220 202 90 126Z" fill="url(#shieldTop)" stroke="#e9fff7" strokeOpacity=".88" />
          <path d="M90 126 220 202 220 354 90 279Z" fill="url(#shieldLeft)" stroke="#65e8f4" strokeOpacity=".72" />
          <path d="M350 126 220 202 220 354 350 279Z" fill="url(#shieldRight)" stroke="#9cf0df" strokeOpacity=".76" />
          <path d="M220 54 350 126 350 279 220 354 90 279 90 126Z" fill="none" stroke="#e8eaff" strokeOpacity=".9" strokeWidth="2" />
          <path d="M220 84 322 140 322 262 220 322 118 262 118 140Z" fill="none" stroke="#89ebdc" strokeOpacity=".42" />
        </g>
        <path
          className="hero-shield-mark"
          d="M220 128 270 148v39c0 41-24 65-50 79-26-14-50-38-50-79v-39l50-20Z"
          fill="#10231f"
          fillOpacity=".86"
          stroke="#e9fff7"
          strokeWidth="3"
        />
        <path d="m198 188 15 15 31-35" fill="none" stroke="#f0ed4b" strokeLinecap="round" strokeLinejoin="round" strokeWidth="6" />
        <path d="M87 126 37 97M353 126l50-29M220 358v34" stroke="#e94fca" strokeDasharray="3 7" strokeOpacity=".82" />
      </svg>
      <div className="hero-signal hero-signal--host">
        <span>HOST + PATH</span>
        <strong>Parsed as text</strong>
      </div>
      <div className="hero-signal hero-signal--privacy">
        <span className="hero-signal-dot" />
        <strong>No site visit</strong>
      </div>
      <div className="hero-data-rail">
        <span>42 URL FEATURES</span>
        <i />
        <span>3 ADVISORY LEVELS</span>
      </div>
    </div>
  )
}

export default function LandingPage() {
  const authenticated = isAuthenticated()
  const [demoUrl, setDemoUrl] = useState('')
  const [demoResult, setDemoResult] = useState(null)
  const [demoError, setDemoError] = useState('')
  const [demoLoading, setDemoLoading] = useState(false)

  const extractFeatures = async (event) => {
    event.preventDefault()
    setDemoLoading(true)
    setDemoError('')
    setDemoResult(null)
    try {
      const { data } = await api.post('/api/features/extract', { url: demoUrl })
      setDemoResult(data)
    } catch (requestError) {
      setDemoError(requestError.response?.data?.message || 'Could not extract URL features.')
    } finally {
      setDemoLoading(false)
    }
  }

  return (
    <main className="landing landing-v2">
      <nav className="landing-nav landing-nav-v2">
        <Brand />
        <div className="landing-links">
          <a href="#features">Platform</a>
          <a href="#technology">How it works</a>
          <Link
            to={authenticated ? '/dashboard' : '/login'}
            className="button button--ghost"
          >
            {authenticated ? 'Dashboard' : 'Sign in'}
          </Link>
        </div>
      </nav>

      <section className="hero-v2">
        <motion.div
          className="hero-copy-v2"
          initial={{ opacity: 0, y: 18 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.55 }}
        >
          <h1>Stay Ahead of Digital Threats with <span>AI-Powered Website Intelligence.</span></h1>
          <p className="hero-description-v2">
            Identify suspicious websites, detect phishing attempts and make safer browsing decisions with intelligent machine learning.
          </p>
          <div className="hero-actions-v2">
            <Link to="/scan" className="button button--primary">
              Scan a website <ArrowRight size={17} />
            </Link>
            <a href="#technology" className="hero-secondary-link">Explore the analysis <ArrowRight size={15} /></a>
          </div>
          <div className="hero-assurance">
            <LockKeyhole size={15} />
            <span>Submitted URLs are analysed as text. We never open them.</span>
          </div>
          <div className="hero-facts">
            <div><strong>42</strong><span>URL-derived features</span></div>
            <div><strong>3</strong><span>advisory outcomes</span></div>
            <div><strong>0</strong><span>website visits</span></div>
          </div>
        </motion.div>

        <motion.div
          className="hero-art-wrap"
          initial={{ opacity: 0, scale: .97 }}
          animate={{ opacity: 1, scale: 1 }}
          transition={{ duration: .65, delay: .08 }}
        >
          <ShieldVisualization />
        </motion.div>
      </section>

      <section className="platform-strip" id="features" aria-label="Platform capabilities">
        <div><ScanLine size={17} /><span><strong>URL intelligence</strong>Lexical signals only</span></div>
        <div><Binary size={17} /><span><strong>Calibrated ML</strong>Risk advisory, not certainty</span></div>
        <div><ShieldCheck size={17} /><span><strong>Safe by design</strong>No automatic site fetches</span></div>
      </section>

      <section className="technology-section technology-section-v2" id="technology">
        <div className="technology-heading">
          <div>
            <h2>See the analysis, not just the claim.</h2>
            <p>Try URL feature extraction using the running API. This preview shows real URL signals without visiting the website.</p>
          </div>
          <Link to={authenticated ? '/scan' : '/register'} className="button button--secondary">
            {authenticated ? 'Open URL scanner' : 'Run a full scan'} <ArrowRight size={16} />
          </Link>
        </div>

        <ol className="technology-pipeline">
          <li>
            <span className="technology-step-icon"><Braces size={18} /></span>
            <div><strong>Parse</strong><small>Validate the URL locally</small></div>
          </li>
          <li>
            <span className="technology-step-icon"><ScanLine size={18} /></span>
            <div><strong>Extract</strong><small>Measure URL-only signals</small></div>
          </li>
          <li>
            <span className="technology-step-icon"><Binary size={18} /></span>
            <div><strong>Assess</strong><small>Apply a calibrated ML model</small></div>
          </li>
          <li>
            <span className="technology-step-icon"><Database size={18} /></span>
            <div><strong>Explain</strong><small>Save a traceable scan result</small></div>
          </li>
        </ol>

        <div className="technology-workbench">
          <section className="technology-demo panel">
            <div className="technology-demo-title">
              <span className="technology-step-icon"><ScanLine size={18} /></span>
              <div>
                <h3>Try URL feature extraction</h3>
                <p>This public preview extracts URL structure only; it does not classify the site.</p>
              </div>
            </div>
            <form className="technology-form" onSubmit={extractFeatures}>
              <label className="sr-only" htmlFor="technology-url">URL to analyse</label>
              <input
                id="technology-url"
                type="url"
                required
                value={demoUrl}
                onChange={(event) => setDemoUrl(event.target.value)}
                placeholder="https://example.com/account"
              />
              <div className="technology-actions">
                <button
                  type="button"
                  className="button button--ghost"
                  onClick={() => {
                    setDemoUrl(sampleUrl)
                    setDemoResult(null)
                    setDemoError('')
                  }}
                >
                  Try sample
                </button>
                <button className="button button--primary" disabled={demoLoading || !demoUrl.trim()}>
                  {demoLoading ? 'Extracting…' : 'Extract features'}
                </button>
              </div>
            </form>
            {demoError && <p className="form-error" role="alert">{demoError}</p>}
            <p className="technology-privacy"><LockKeyhole size={14} /> The API parses URL text only; it never opens or fetches the site.</p>
          </section>

          <section className="technology-output panel" aria-live="polite">
            {!demoResult ? (
              <div className="technology-empty">
                <Server size={22} />
                <p>{demoLoading ? 'Extracting URL features…' : 'Your extracted signals will appear here.'}</p>
              </div>
            ) : (
              <motion.div
                className="technology-result"
                initial={{ opacity: 0, y: 8 }}
                animate={{ opacity: 1, y: 0 }}
              >
                <div className="technology-result-heading">
                  <div>
                    <span>FEATURE EXTRACTION COMPLETE</span>
                    <h3>{Object.values(demoResult.features).filter((value) => typeof value === 'number').length} numeric URL features extracted</h3>
                  </div>
                  <span className="technology-safe-tag">No site visit</span>
                </div>
                <div className="technology-metrics">
                  <div><span>URL length</span><strong>{demoResult.features.url_length}</strong></div>
                  <div><span>Subdomains</span><strong>{demoResult.features.subdomain_count}</strong></div>
                  <div><span>Keyword signals</span><strong>{demoResult.features.suspicious_keyword_count}</strong></div>
                </div>
                <div className="technology-indicators">
                  <strong>Observed indicators</strong>
                  {demoResult.indicators.length ? (
                    <ul>{demoResult.indicators.slice(0, 4).map((indicator) => <li key={indicator}>{indicator}</li>)}</ul>
                  ) : (
                    <p>No URL warning indicators were returned for this input.</p>
                  )}
                </div>
                <p className="technology-disclaimer">
                  This preview is not a phishing verdict. {authenticated
                    ? 'Open the URL scanner to run the full model assessment and save the result.'
                    : 'Sign in to run the full model assessment and save the result.'}
                </p>
              </motion.div>
            )}
          </section>
        </div>

        <div className="technology-stack" aria-label="Technology stack">
          <span>React + Vite</span>
          <span>Flask API</span>
          <span>Scikit-learn</span>
          <span>MySQL / SQLite</span>
        </div>
      </section>

      <footer className="landing-footer">
        <Brand compact />
        <span>Machine-learning guidance for more informed link decisions.</span>
        <Link to={authenticated ? '/dashboard' : '/register'}>
          {authenticated ? 'Dashboard' : 'Create an account'} <ArrowRight size={14} />
        </Link>
      </footer>
    </main>
  )
}

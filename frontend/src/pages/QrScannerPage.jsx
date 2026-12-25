import { useState } from 'react'
import { motion } from 'framer-motion'
import { ImageUp, QrCode, ShieldCheck, TriangleAlert } from 'lucide-react'
import { api } from '../api'
import { notifyScanCompleted } from '../preferences'

export default function QrScannerPage() {
  const [file, setFile] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [result, setResult] = useState(null)

  const submit = async (event) => {
    event.preventDefault()
    if (!file) {
      setError('Choose a QR-code image first.')
      return
    }

    setLoading(true)
    setError('')
    setResult(null)
    try {
      const body = new FormData()
      body.append('image', file)
      const response = await api.post('/api/qr/scan', body)
      setResult(response.data)
      notifyScanCompleted(response.data.scan)
    } catch (requestError) {
      setError(requestError.response?.data?.message || 'QR code could not be processed.')
    } finally {
      setLoading(false)
    }
  }

  const classification = result?.scan?.classification
  const StatusIcon = classification === 'phishing' ? TriangleAlert : ShieldCheck

  return (
    <div className="page">
      <div className="page-heading">
        <div>
          <p className="eyebrow">QR INTELLIGENCE</p>
          <h1>Scan a QR code</h1>
        </div>
      </div>

      <section className="qr-layout">
        <form className="panel qr-upload" onSubmit={submit}>
          <span className="qr-icon"><QrCode size={25} /></span>
          <h2>Upload QR image</h2>
          <p>We’ll extract the encoded text and analyse supported website URLs. The URL will never be opened.</p>
          <label className="upload-target">
            <ImageUp size={23} />
            <strong>{file ? file.name : 'Choose an image'}</strong>
            <span>PNG, JPEG or WEBP · Up to 5 MB</span>
            <input
              type="file"
              accept="image/png,image/jpeg,image/webp"
              onChange={(event) => {
                setFile(event.target.files?.[0] || null)
                setResult(null)
                setError('')
              }}
            />
          </label>
          {error && <p className="form-error">{error}</p>}
          <button className="button button--primary button--wide" disabled={loading || !file}>
            {loading ? 'Extracting and analysing...' : 'Extract & scan'}
          </button>
        </form>

        <section className="panel qr-result">
          {!result ? (
            <div className="empty-state">
              <QrCode size={28} />
              <p>Scan results will appear here</p>
              <span>Upload an image containing one QR code.</span>
            </div>
          ) : (
            <motion.div initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }}>
              <p className="panel-kicker">EXTRACTED URL</p>
              <div className="extracted-url">{result.extracted_url}</div>
              <div className={`qr-status qr-status--${classification}`}>
                <StatusIcon size={20} />
                <div>
                  <span>Machine-learning advisory</span>
                  <strong>{classification} · Risk {result.scan.risk_score}/100</strong>
                </div>
              </div>
              <div className="qr-result-note">
                <ShieldCheck size={16} />
                <span>URL was analysed without opening it. This prediction is not a safety guarantee.</span>
              </div>
            </motion.div>
          )}
        </section>
      </section>
    </div>
  )
}

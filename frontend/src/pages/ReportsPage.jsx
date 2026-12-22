import { useEffect, useMemo, useState } from 'react'
import { Link } from 'react-router-dom'
import { motion } from 'framer-motion'
import { Download, FileText, Search } from 'lucide-react'
import { api } from '../api'
import { downloadScanReport } from '../reports'

export default function ReportsPage() {
  const [scans, setScans] = useState([])
  const [search, setSearch] = useState('')
  const [classification, setClassification] = useState('all')
  const [loading, setLoading] = useState(true)
  const [downloadingId, setDownloadingId] = useState(null)
  const [error, setError] = useState('')

  useEffect(() => {
    api.get('/api/scan/history')
      .then(({ data }) => setScans(data.scans))
      .catch((requestError) => {
        setError(requestError.response?.data?.message || 'Could not load scan reports.')
      })
      .finally(() => setLoading(false))
  }, [])

  const filteredScans = useMemo(() => scans.filter((scan) => {
    const matchesClassification =
      classification === 'all' || scan.classification === classification
    const matchesSearch = scan.url.toLowerCase().includes(search.trim().toLowerCase())
    return matchesClassification && matchesSearch
  }), [scans, classification, search])

  const downloadReport = async (scanId) => {
    setDownloadingId(scanId)
    setError('')
    try {
      const { data } = await api.get(`/api/scan/${scanId}`)
      await downloadScanReport(data)
    } catch (requestError) {
      setError(requestError.response?.data?.message || 'Could not generate this report.')
    } finally {
      setDownloadingId(null)
    }
  }

  const phishingCount = scans.filter((scan) => scan.classification === 'phishing').length

  return (
    <div className="page reports-page">
      <motion.div
        className="page-heading"
        initial={{ opacity: 0, y: 8 }}
        animate={{ opacity: 1, y: 0 }}
      >
        <div>
          <h1>Security reports</h1>
          <p className="history-subtitle">Download a PDF for any saved URL or QR scan.</p>
        </div>
        <div className="report-summary">
          <span><strong>{scans.length}</strong> saved scans</span>
          <span><strong>{phishingCount}</strong> phishing alerts</span>
        </div>
      </motion.div>

      <section className="panel history-panel">
        <div className="history-toolbar">
          <label className="history-search">
            <Search size={17} />
            <input
              type="search"
              placeholder="Find a saved scan"
              value={search}
              onChange={(event) => setSearch(event.target.value)}
              aria-label="Search reports by URL"
            />
          </label>
          <label className="history-filter">
            <span>Classification</span>
            <select value={classification} onChange={(event) => setClassification(event.target.value)}>
              <option value="all">All results</option>
              <option value="safe">Safe</option>
              <option value="suspicious">Suspicious</option>
              <option value="phishing">Phishing</option>
            </select>
          </label>
        </div>

        {error && <p className="form-error report-error" role="alert">{error}</p>}
        {loading ? (
          <div className="empty-state" role="status"><p>Loading saved scans…</p></div>
        ) : filteredScans.length ? (
          <div className="history-table-wrap">
            <table className="history-table">
              <thead>
                <tr>
                  <th>Website URL</th>
                  <th>Scanned</th>
                  <th>Classification</th>
                  <th>Risk</th>
                  <th><span className="sr-only">Report actions</span></th>
                </tr>
              </thead>
              <tbody>
                {filteredScans.map((scan) => (
                  <tr key={scan.scan_id}>
                    <td className="history-url" title={scan.url}>{scan.url}</td>
                    <td>{new Date(scan.created_at).toLocaleString()}</td>
                    <td><span className={`badge badge--${scan.classification}`}>{scan.classification}</span></td>
                    <td><strong>{scan.risk_score}/100</strong></td>
                    <td className="report-actions">
                      <Link className="details-link" to={`/scan/${scan.scan_id}`}>Details</Link>
                      <button
                        className="button button--ghost report-download"
                        type="button"
                        disabled={downloadingId !== null}
                        onClick={() => downloadReport(scan.scan_id)}
                        aria-label={`Download PDF report for ${scan.url}`}
                      >
                        <Download size={14} />
                        {downloadingId === scan.scan_id ? 'Preparing…' : 'PDF'}
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          <div className="empty-state report-empty">
            <FileText size={26} />
            <p>{scans.length ? 'No saved scans match these filters.' : 'Reports appear after your first URL or QR scan.'}</p>
            {!scans.length && <Link to="/scan" className="button button--secondary">Scan a website</Link>}
          </div>
        )}
      </section>
      <p className="report-note">Each PDF is generated from the saved scan result. A classification is a security advisory, not a guarantee.</p>
    </div>
  )
}

import { useEffect, useMemo, useState } from 'react'
import { Link } from 'react-router-dom'
import { motion } from 'framer-motion'
import { ArrowUpRight, Search, ScanLine } from 'lucide-react'
import { api } from '../api'

export default function ScanHistoryPage() {
  const [scans, setScans] = useState([])
  const [search, setSearch] = useState('')
  const [classification, setClassification] = useState('all')
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    api.get('/api/scan/history')
      .then(({ data }) => setScans(data.scans))
      .catch((requestError) => {
        setError(requestError.response?.data?.message || 'Could not load scan history.')
      })
      .finally(() => setLoading(false))
  }, [])

  const filteredScans = useMemo(() => scans.filter((scan) => {
    const matchesClassification =
      classification === 'all' || scan.classification === classification
    const matchesSearch = scan.url.toLowerCase().includes(search.trim().toLowerCase())
    return matchesClassification && matchesSearch
  }), [scans, classification, search])

  return (
    <div className="page">
      <motion.div
        className="page-heading"
        initial={{ opacity: 0, y: 8 }}
        animate={{ opacity: 1, y: 0 }}
      >
        <div>
          <p className="eyebrow">SECURITY RECORDS</p>
          <h1>Scan history</h1>
          <p className="history-subtitle">Every URL scan saved to your account, including QR scans.</p>
        </div>
        <span className="history-count">{scans.length} {scans.length === 1 ? 'scan' : 'scans'}</span>
      </motion.div>

      <section className="panel history-panel">
        <div className="history-toolbar">
          <label className="history-search">
            <Search size={17} />
            <input
              type="search"
              placeholder="Search scanned URLs"
              value={search}
              onChange={(event) => setSearch(event.target.value)}
              aria-label="Search scanned URLs"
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

        {error && <p className="form-error">{error}</p>}
        {loading ? (
          <div className="empty-state"><p>Loading saved scans…</p></div>
        ) : filteredScans.length ? (
          <div className="history-table-wrap">
            <table className="history-table">
              <thead>
                <tr>
                  <th>Website URL</th>
                  <th>Scanned</th>
                  <th>Classification</th>
                  <th>Risk</th>
                  <th>Status</th>
                  <th><span className="sr-only">Details</span></th>
                </tr>
              </thead>
              <tbody>
                {filteredScans.map((scan) => (
                  <tr key={scan.scan_id}>
                    <td className="history-url" title={scan.url}>{scan.url}</td>
                    <td>{new Date(scan.created_at).toLocaleString()}</td>
                    <td><span className={`badge badge--${scan.classification}`}>{scan.classification}</span></td>
                    <td><strong>{scan.risk_score}/100</strong></td>
                    <td><span className="history-status">{scan.status}</span></td>
                    <td>
                      <Link className="details-link" to={`/scan/${scan.scan_id}`} aria-label={`View scan details for ${scan.url}`}>
                        Details <ArrowUpRight size={14} />
                      </Link>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          <div className="empty-state">
            <ScanLine size={25} />
            <p>{scans.length ? 'No scans match these filters.' : 'No scans saved yet.'}</p>
            {!scans.length && <Link to="/scan" className="button button--secondary">Scan a website</Link>}
          </div>
        )}
      </section>
    </div>
  )
}

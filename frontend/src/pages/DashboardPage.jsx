import { useCallback, useEffect, useMemo, useState } from 'react'
import { Link } from 'react-router-dom'
import { motion } from 'framer-motion'
import {
  ArrowUpRight,
  FileText,
  Globe2,
  ScanLine,
  ShieldCheck,
  TriangleAlert,
} from 'lucide-react'
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'
import { api } from '../api'

const threatColors = {
  safe: '#27c87a',
  suspicious: '#ffb13b',
  phishing: '#ff4658',
}

const metricCards = [
  { key: 'total_scans', label: 'Total scans', icon: ScanLine, tone: 'teal' },
  { key: 'safe', label: 'Safe', icon: ShieldCheck, tone: 'green' },
  { key: 'suspicious', label: 'Suspicious', icon: TriangleAlert, tone: 'amber' },
  { key: 'phishing', label: 'Phishing', icon: Globe2, tone: 'red' },
]

const formatDay = (date) => new Date(`${date}T00:00:00`).toLocaleDateString(undefined, {
  weekday: 'short',
})

export default function DashboardPage() {
  const [stats, setStats] = useState(null)
  const [history, setHistory] = useState([])
  const [distribution, setDistribution] = useState([])
  const [activity, setActivity] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  const loadDashboard = useCallback(async () => {
    try {
      const [statsResponse, historyResponse, distributionResponse, activityResponse] = await Promise.all([
        api.get('/api/dashboard/stats'),
        api.get('/api/scan/history'),
        api.get('/api/dashboard/threat-distribution'),
        api.get('/api/dashboard/activity'),
      ])
      setStats(statsResponse.data)
      setHistory(historyResponse.data.scans)
      setDistribution(distributionResponse.data.distribution)
      setActivity(activityResponse.data.activity.map((day) => ({
        ...day,
        label: formatDay(day.date),
      })))
    } catch (requestError) {
      setError(requestError.response?.data?.message || 'Dashboard data is unavailable.')
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    loadDashboard()
  }, [loadDashboard])

  const retryDashboard = () => {
    setLoading(true)
    setError('')
    loadDashboard()
  }

  const chartData = useMemo(() => ['safe', 'suspicious', 'phishing'].map((classification) => ({
    name: classification,
    count: distribution.find((entry) => entry.classification === classification)?.count || 0,
    color: threatColors[classification],
  })), [distribution])
  const scansLastWeek = activity.reduce((sum, day) => sum + day.count, 0)
  const totalDistribution = chartData.reduce((sum, item) => sum + item.count, 0)

  return (
    <div className="page dashboard-page">
      <header className="dashboard-heading">
        <div>
          <h1>Threat dashboard</h1>
          <p>Real scan activity, interpreted with care.</p>
        </div>
        <Link className="button dashboard-primary-action" to="/scan">
          <ScanLine size={16} /> Scan a URL
        </Link>
      </header>

      {error && (
        <div className="dashboard-error" role="alert">
          <span>{error}</span>
          <button type="button" onClick={retryDashboard}>Retry</button>
        </div>
      )}

      <section className="dashboard-metrics" aria-label="Scan totals" aria-busy={loading}>
        {metricCards.map(({ key, label, icon: Icon, tone }, index) => (
          <motion.article
            className={`dashboard-metric dashboard-metric--${tone}`}
            key={key}
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: index * 0.05, duration: 0.25 }}
          >
            <div className="dashboard-metric-top">
              <span>{label}</span>
              <Icon size={16} />
            </div>
            <strong>{loading ? '—' : (stats?.[key] ?? 0).toLocaleString()}</strong>
            <small>{key === 'total_scans' ? 'Saved to your account' : 'Saved scan results'}</small>
          </motion.article>
        ))}
      </section>

      <section className="dashboard-chart-grid">
        <article className="dashboard-panel dashboard-activity-panel">
          <div className="dashboard-panel-heading">
            <div>
              <span>LAST 7 DAYS</span>
              <h2>Scan activity</h2>
            </div>
            <div className="dashboard-panel-total">
              <strong>{loading ? '—' : scansLastWeek}</strong>
              <small>scans</small>
            </div>
          </div>
          {loading ? (
            <div className="dashboard-chart-loading" role="status">Loading activity…</div>
          ) : (
            <div className="dashboard-chart">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={activity} margin={{ top: 8, right: 8, left: -20, bottom: 0 }}>
                  <CartesianGrid vertical={false} stroke="rgba(159,170,184,.16)" />
                  <XAxis dataKey="label" axisLine={false} tickLine={false} tick={{ fill: '#b5bec2', fontSize: 11 }} />
                  <YAxis allowDecimals={false} axisLine={false} tickLine={false} tick={{ fill: '#a7b0b4', fontSize: 10 }} />
                  <Tooltip
                    cursor={{ fill: 'rgba(155,92,255,.10)' }}
                    contentStyle={{ background: '#171c23', border: '1px solid #454d58', borderRadius: 9, color: '#f4f5f2' }}
                    formatter={(value) => [value, 'Scans']}
                  />
                  <Bar dataKey="count" fill="#9b5cff" radius={[4, 4, 0, 0]} maxBarSize={34} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          )}
        </article>

        <article className="dashboard-panel dashboard-distribution-panel">
          <div className="dashboard-panel-heading">
            <div>
              <span>ALL SAVED SCANS</span>
              <h2>Threat distribution</h2>
            </div>
            <Link to="/history" aria-label="View all scans"><ArrowUpRight size={17} /></Link>
          </div>
          {loading ? (
            <div className="dashboard-chart-loading" role="status">Loading distribution…</div>
          ) : totalDistribution === 0 ? (
            <div className="dashboard-chart-empty">
              <ScanLine size={22} />
              <p>Your saved classifications will appear here.</p>
            </div>
          ) : (
            <div className="distribution-content">
              <div className="distribution-chart">
                <ResponsiveContainer width="100%" height="100%">
                  <PieChart>
                    <Pie
                      data={chartData}
                      dataKey="count"
                      nameKey="name"
                      innerRadius="69%"
                      outerRadius="91%"
                      paddingAngle={3}
                      stroke="none"
                    >
                      {chartData.map((item) => <Cell key={item.name} fill={item.color} />)}
                    </Pie>
                    <Tooltip
                      contentStyle={{ background: '#171c23', border: '1px solid #454d58', borderRadius: 9, color: '#f4f5f2' }}
                    />
                  </PieChart>
                </ResponsiveContainer>
                <div className="distribution-total">
                  <strong>{totalDistribution.toLocaleString()}</strong>
                  <span>scans</span>
                </div>
              </div>
              <div className="distribution-legend">
                {chartData.map((item) => (
                  <div key={item.name}>
                    <span><i style={{ background: item.color }} />{item.name}</span>
                    <strong>{item.count.toLocaleString()}</strong>
                  </div>
                ))}
              </div>
            </div>
          )}
        </article>
      </section>

      <section className="dashboard-lower-grid">
        <article className="dashboard-panel dashboard-recent-panel">
          <div className="dashboard-panel-heading">
            <div>
              <span>ACCOUNT RECORDS</span>
              <h2>Recent scans</h2>
            </div>
            <Link to="/history">View history <ArrowUpRight size={14} /></Link>
          </div>
          {loading ? (
            <div className="dashboard-chart-loading" role="status">Loading saved scans…</div>
          ) : history.length ? (
            <div className="dashboard-table-wrap">
              <table className="dashboard-table">
                <thead>
                  <tr><th>URL</th><th>Result</th><th>Risk</th><th>Scanned</th><th /></tr>
                </thead>
                <tbody>
                  {history.slice(0, 6).map((scan) => (
                    <tr key={scan.scan_id}>
                      <td title={scan.url}>{scan.url}</td>
                      <td><span className={`badge badge--${scan.classification}`}>{scan.classification}</span></td>
                      <td>{scan.risk_score}/100</td>
                      <td>{new Date(scan.created_at).toLocaleDateString()}</td>
                      <td>
                        <Link to={`/scan/${scan.scan_id}`} aria-label={`Open scan ${scan.scan_id}`}>
                          <ArrowUpRight size={15} />
                        </Link>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          ) : (
            <div className="dashboard-chart-empty dashboard-no-scans">
              <ScanLine size={23} />
              <p>No saved scans yet.</p>
              <Link to="/scan">Run your first scan</Link>
            </div>
          )}
        </article>

        <aside className="dashboard-guidance">
          <div className="guidance-mark"><ShieldCheck size={19} /></div>
          <div>
            <span>ANALYSIS NOTE</span>
            <h2>A careful signal, not a guarantee.</h2>
            <p>Scans use URL structure only. PHISHGUARD AI never opens submitted links, and a Safe result cannot guarantee a website is harmless.</p>
          </div>
          <Link to="/reports"><FileText size={15} /> Review scan reports</Link>
        </aside>
      </section>
    </div>
  )
}

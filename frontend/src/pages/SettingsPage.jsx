import { useEffect, useState } from 'react'
import { motion } from 'framer-motion'
import { Bell, Check, MonitorCog, UserRound } from 'lucide-react'
import { useLocation } from 'react-router-dom'
import { api } from '../api'
import { updateStoredUser } from '../auth'
import { applyAppPreferences, getReduceMotionPreference, setReduceMotionPreference } from '../preferences'

export default function SettingsPage() {
  const location = useLocation()
  const [profile, setProfile] = useState(null)
  const [name, setName] = useState('')
  const [theme, setTheme] = useState('dark')
  const [notifications, setNotifications] = useState(false)
  const [reduceMotion, setReduceMotion] = useState(getReduceMotionPreference)
  const [loading, setLoading] = useState(true)
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState('')
  const [saved, setSaved] = useState(false)

  useEffect(() => {
    api.get('/api/auth/profile')
      .then(({ data }) => {
        setProfile(data.user)
        setName(data.user.name)
        setTheme(data.user.theme_preference || 'dark')
        setNotifications(Boolean(data.user.notifications_enabled))
        applyAppPreferences(data.user)
      })
      .catch((requestError) => {
        setError(requestError.response?.data?.message || 'Could not load account settings.')
      })
      .finally(() => setLoading(false))
  }, [])

  useEffect(() => {
    if (loading || location.hash !== '#notifications') return
    document.getElementById('notifications')?.focus()
  }, [loading, location.hash])

  const changeNotifications = async (enabled) => {
    setError('')
    if (enabled) {
      if (!('Notification' in window)) {
        setError('Desktop notifications are not supported by this browser.')
        return
      }
      let permission
      try {
        permission = window.Notification.permission === 'default'
          ? await window.Notification.requestPermission()
          : window.Notification.permission
      } catch {
        setError('The browser could not request notification permission.')
        return
      }
      if (permission !== 'granted') {
        setError('Allow notifications in your browser to enable desktop alerts.')
        return
      }
    }
    setNotifications(enabled)
    setSaved(false)
  }

  const saveSettings = async (event) => {
    event.preventDefault()
    setSaving(true)
    setError('')
    setSaved(false)
    try {
      const { data } = await api.patch('/api/auth/profile', {
        name,
        theme_preference: theme,
        notifications_enabled: notifications,
      })
      setProfile(data.user)
      setName(data.user.name)
      setTheme(data.user.theme_preference)
      setNotifications(Boolean(data.user.notifications_enabled))
      updateStoredUser(data.user)
      applyAppPreferences(data.user)
      setSaved(true)
    } catch (requestError) {
      setError(requestError.response?.data?.message || 'Could not save your settings.')
    } finally {
      setSaving(false)
    }
  }

  return (
    <div className="page settings-page">
      <motion.div
        className="page-heading"
        initial={{ opacity: 0, y: 8 }}
        animate={{ opacity: 1, y: 0 }}
      >
        <div>
          <h1>Settings</h1>
          <p className="history-subtitle">Manage your profile and how PHISHGUARD AI behaves on this device.</p>
        </div>
      </motion.div>

      {error && <p className="form-error" role="alert">{error}</p>}
      {loading ? (
        <div className="panel settings-loading" role="status">Loading account settings…</div>
      ) : profile ? (
        <form className="settings-form" onSubmit={saveSettings}>
          <section className="panel settings-section">
            <div className="settings-section-heading">
              <span className="settings-icon"><UserRound size={18} /></span>
              <div>
                <h2>Profile</h2>
                <p>Your account identity used for saved scans.</p>
              </div>
            </div>
            <div className="settings-fields">
              <label className="settings-field">
                <span>Display name</span>
                <input
                  autoComplete="name"
                  maxLength={100}
                  required
                  value={name}
                  onChange={(event) => {
                    setName(event.target.value)
                    setSaved(false)
                  }}
                />
              </label>
              <div className="settings-field">
                <span>Email address</span>
                <div className="settings-readonly">{profile.email}</div>
              </div>
            </div>
          </section>

          <section className="panel settings-section">
            <div className="settings-section-heading">
              <span className="settings-icon"><MonitorCog size={18} /></span>
              <div>
                <h2>Appearance</h2>
                <p>Choose the interface theme and motion level.</p>
              </div>
            </div>
            <label className="settings-field settings-theme-field">
              <span>Theme</span>
              <select value={theme} onChange={(event) => {
                setTheme(event.target.value)
                setSaved(false)
              }}>
                <option value="dark">Dark</option>
                <option value="light">Light</option>
              </select>
            </label>
            <label className="settings-option">
              <span>
                <strong>Reduce motion</strong>
                <small>Limit decorative movement and transitions.</small>
              </span>
              <input
                type="checkbox"
                checked={reduceMotion}
                onChange={(event) => {
                  setReduceMotion(event.target.checked)
                  setReduceMotionPreference(event.target.checked)
                }}
              />
            </label>
          </section>

          <section className="panel settings-section" id="notifications" tabIndex={-1}>
            <div className="settings-section-heading">
              <span className="settings-icon"><Bell size={18} /></span>
              <div>
                <h2>Notifications</h2>
                <p>Show a desktop alert when a URL or QR scan finishes.</p>
              </div>
            </div>
            <label className="settings-option">
              <span>
                <strong>Scan completion alerts</strong>
                <small>Requires browser notification permission.</small>
              </span>
              <input
                type="checkbox"
                checked={notifications}
                onChange={(event) => changeNotifications(event.target.checked)}
              />
            </label>
          </section>

          <div className="settings-actions">
            {saved && <span className="settings-saved" role="status"><Check size={15} /> Settings saved</span>}
            <button className="button button--primary" disabled={saving || !name.trim()}>
              {saving ? 'Saving…' : 'Save settings'}
            </button>
          </div>
        </form>
      ) : (
        <div className="panel settings-loading">
          <p>Account settings are unavailable. Sign in again and retry.</p>
        </div>
      )}
    </div>
  )
}

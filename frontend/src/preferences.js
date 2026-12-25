import { getStoredUser } from './auth'

const REDUCE_MOTION_KEY = 'phishguard_reduce_motion'

export const getReduceMotionPreference = () =>
  localStorage.getItem(REDUCE_MOTION_KEY) === 'true'

export const setReduceMotionPreference = (enabled) => {
  localStorage.setItem(REDUCE_MOTION_KEY, String(enabled))
  applyAppPreferences(getStoredUser())
  window.dispatchEvent(new Event('phishguard:settings-updated'))
}

export const applyAppPreferences = (user) => {
  if (typeof document === 'undefined' || !document.documentElement) return
  document.documentElement.dataset.theme =
    user?.theme_preference === 'light' ? 'light' : 'dark'
  document.documentElement.dataset.reduceMotion =
    getReduceMotionPreference() ? 'true' : 'false'
}

export const notifyScanCompleted = (scan) => {
  const user = getStoredUser()
  const BrowserNotification =
    typeof window === 'undefined' ? null : window.Notification
  if (
    !user?.notifications_enabled ||
    !BrowserNotification ||
    BrowserNotification.permission !== 'granted'
  ) return

  new BrowserNotification(`Scan complete: ${scan.classification}`, {
    body: `Risk score ${scan.risk_score}/100. This is an advisory, not a safety guarantee.`,
    icon: '/favicon.svg',
  })
}

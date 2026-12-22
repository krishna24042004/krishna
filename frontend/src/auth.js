export const getStoredUser = () => {
  try {
    return JSON.parse(localStorage.getItem('phishguard_user'))
  } catch {
    return null
  }
}

export const isAuthenticated = () =>
  Boolean(localStorage.getItem('phishguard_token'))

export const getProtectedRouteNotice = (pathname) => {
  if (pathname === '/qr') {
    return 'Sign in before scanning a QR code. Your scan result will be saved to your account.'
  }
  if (pathname === '/scan' || pathname.startsWith('/scan/')) {
    return 'Sign in before scanning a URL. Your scan history will be saved to your account.'
  }
  return 'Sign in to access your account.'
}

export const saveSession = (payload) => {
  localStorage.setItem('phishguard_token', payload.access_token)
  localStorage.setItem('phishguard_user', JSON.stringify(payload.user))
}

export const updateStoredUser = (user) => {
  localStorage.setItem('phishguard_user', JSON.stringify(user))
  window.dispatchEvent(new Event('phishguard:user-updated'))
}

export const clearSession = () => {
  localStorage.removeItem('phishguard_token')
  localStorage.removeItem('phishguard_user')
}

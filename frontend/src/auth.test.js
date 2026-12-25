import { describe, expect, it } from 'vitest'
import { getProtectedRouteNotice } from './auth'

describe('protected route notices', () => {
  it('explains that URL scans require sign-in', () => {
    expect(getProtectedRouteNotice('/scan')).toContain('Sign in before scanning a URL')
    expect(getProtectedRouteNotice('/scan/42')).toContain('scan history')
  })

  it('explains that QR scans require sign-in', () => {
    expect(getProtectedRouteNotice('/qr')).toContain('Sign in before scanning a QR code')
  })

  it('provides a general message for other protected pages', () => {
    expect(getProtectedRouteNotice('/settings')).toBe('Sign in to access your account.')
  })
})

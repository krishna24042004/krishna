import { renderToStaticMarkup } from 'react-dom/server'
import { MemoryRouter } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

const auth = vi.hoisted(() => ({
  isAuthenticated: vi.fn(),
}))

vi.mock('../auth', () => auth)

import { isAuthenticated } from '../auth'
import LandingPage from './LandingPage'

const renderLandingPage = () => renderToStaticMarkup(
  <MemoryRouter>
    <LandingPage />
  </MemoryRouter>,
)

describe('landing page navigation', () => {
  beforeEach(() => {
    vi.clearAllMocks()
  })

  it('shows sign-in and registration actions to guests', () => {
    isAuthenticated.mockReturnValue(false)

    const markup = renderLandingPage()

    expect(markup).toContain('href="/login"')
    expect(markup).toContain('Sign in')
    expect(markup).toContain('href="/register"')
    expect(markup).toContain('Create an account')
  })

  it('shows dashboard and scanner actions to signed-in users', () => {
    isAuthenticated.mockReturnValue(true)

    const markup = renderLandingPage()

    expect(markup).toContain('href="/dashboard"')
    expect(markup).toContain('Dashboard')
    expect(markup).toContain('href="/scan"')
    expect(markup).not.toContain('Sign in')
    expect(markup).not.toContain('Create an account')
  })
})

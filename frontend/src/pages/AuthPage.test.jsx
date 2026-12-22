import { renderToStaticMarkup } from 'react-dom/server'
import { MemoryRouter } from 'react-router-dom'
import { describe, expect, it, vi } from 'vitest'

const auth = vi.hoisted(() => ({
  saveSession: vi.fn(),
}))

vi.mock('../auth', () => auth)

import AuthPage from './AuthPage'

describe('login notices', () => {
  it('shows the reason a guest was redirected from a protected scan route', () => {
    const markup = renderToStaticMarkup(
      <MemoryRouter
        initialEntries={[{
          pathname: '/login',
          state: { notice: 'Sign in before scanning a URL. Your scan history will be saved to your account.' },
        }]}
      >
        <AuthPage mode="login" />
      </MemoryRouter>,
    )

    expect(markup).toContain('role="status"')
    expect(markup).toContain('Sign in before scanning a URL.')
  })

  it('does not show a redirect notice on a direct login visit', () => {
    const markup = renderToStaticMarkup(
      <MemoryRouter initialEntries={['/login']}>
        <AuthPage mode="login" />
      </MemoryRouter>,
    )

    expect(markup).not.toContain('auth-notice')
  })
})

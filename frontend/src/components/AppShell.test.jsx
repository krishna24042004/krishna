import { renderToStaticMarkup } from 'react-dom/server'
import { MemoryRouter } from 'react-router-dom'
import { describe, expect, it, vi } from 'vitest'

const auth = vi.hoisted(() => ({
  clearSession: vi.fn(),
  getStoredUser: vi.fn(() => ({ name: 'Jordan Lee', email: 'jordan@example.com' })),
}))

vi.mock('../auth', () => auth)

import AppShell from './AppShell'

describe('app shell profile navigation', () => {
  it('makes the profile avatar a labeled link to account settings', () => {
    const markup = renderToStaticMarkup(
      <MemoryRouter>
        <AppShell />
      </MemoryRouter>,
    )

    expect(markup).toContain('href="/settings#notifications"')
    expect(markup).toContain('aria-label="Manage notification settings"')
    expect(markup).toContain('href="/settings"')
    expect(markup).toContain('aria-label="Open profile settings for Jordan Lee"')
    expect(markup).toContain('title="jordan@example.com"')
  })
})

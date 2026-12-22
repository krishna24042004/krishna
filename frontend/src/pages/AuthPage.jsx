import { useState } from 'react'
import { Link, useLocation, useNavigate } from 'react-router-dom'
import { motion } from 'framer-motion'
import { api } from '../api'
import { saveSession } from '../auth'
import Brand from '../components/Brand'

export default function AuthPage({ mode = 'login' }) {
  const [form, setForm] = useState({ name: '', email: '', password: '' })
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)
  const navigate = useNavigate()
  const location = useLocation()
  const isRegister = mode === 'register'
  const notice = typeof location.state?.notice === 'string' ? location.state.notice : ''

  const submit = async (event) => {
    event.preventDefault()
    setLoading(true)
    setError('')
    try {
      const response = await api.post(
        `/api/auth/${isRegister ? 'register' : 'login'}`,
        form,
      )
      saveSession(response.data)
      navigate('/dashboard')
    } catch (requestError) {
      setError(requestError.response?.data?.message || 'Unable to authenticate.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <main className="auth-page">
      <motion.section
        className="auth-card"
        initial={{ opacity: 0, y: 16 }}
        animate={{ opacity: 1, y: 0 }}
      >
        <Brand />
        <p className="eyebrow">{isRegister ? 'CREATE ACCOUNT' : 'SECURE ACCESS'}</p>
        <h1>{isRegister ? 'Join PHISHGUARD' : 'Welcome back'}</h1>
        {notice && <p className="auth-notice" role="status">{notice}</p>}
        <form onSubmit={submit}>
          {isRegister && (
            <label>
              Full name
              <input value={form.name} onChange={(event) => setForm({ ...form, name: event.target.value })} required />
            </label>
          )}
          <label>
            Email
            <input type="email" value={form.email} onChange={(event) => setForm({ ...form, email: event.target.value })} required />
          </label>
          <label>
            Password
            <input type="password" value={form.password} onChange={(event) => setForm({ ...form, password: event.target.value })} required />
          </label>
          {error && <p className="form-error">{error}</p>}
          <button className="button button--primary button--wide" disabled={loading}>
            {loading ? 'Please wait...' : isRegister ? 'Create account' : 'Sign in'}
          </button>
        </form>
        <p className="auth-switch">
          {isRegister ? 'Already have an account?' : 'New to PHISHGUARD?'}
          <Link to={isRegister ? '/login' : '/register'}>
            {isRegister ? ' Sign in' : ' Create account'}
          </Link>
        </p>
      </motion.section>
    </main>
  )
}

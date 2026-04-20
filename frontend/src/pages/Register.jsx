import { useState } from 'react'
import { useNavigate, Link } from 'react-router-dom'
import { register } from '../services/api'
import { useAuth } from '../context/AuthContext'
import toast from 'react-hot-toast'

export default function Register() {
  const [form, setForm]       = useState({ email: '', username: '', password: '' })
  const [loading, setLoading] = useState(false)
  const { loginUser } = useAuth()
  const navigate = useNavigate()

  const handleSubmit = async e => {
    e.preventDefault()
    if (form.password.length < 8) { toast.error('Password must be at least 8 characters.'); return }
    setLoading(true)
    try {
      const res = await register(form)
      loginUser(res.data.token, res.data.user)
      toast.success('Welcome to SnapCook!')
      navigate('/')
    } catch (err) {
      toast.error(err.response?.data?.error || 'Registration failed.')
    } finally { setLoading(false) }
  }

  return (
    <div className="auth-wrap">
      <div className="auth-logo">
        <div className="auth-logo-icon">🍳</div>
        <h1>Snap<span>Cook</span></h1>
        <p>Your AI food companion</p>
      </div>

      <div className="auth-card">
        <h2 style={{ fontSize: '1.1rem', fontWeight: 700, marginBottom: 20,
                     letterSpacing: '-0.3px' }}>
          Create account
        </h2>
        <form onSubmit={handleSubmit}>
          {[
            { label: 'Email',    key: 'email',    type: 'email',    ph: 'you@example.com' },
            { label: 'Username', key: 'username', type: 'text',     ph: 'snapcookuser'    },
            { label: 'Password', key: 'password', type: 'password', ph: 'Min. 8 characters' },
          ].map(({ label, key, type, ph }) => (
            <div className="form-group" key={key}>
              <label className="form-label">{label}</label>
              <input className="form-input" type={type} required placeholder={ph}
                value={form[key]} onChange={e => setForm({ ...form, [key]: e.target.value })} />
            </div>
          ))}
          <div style={{ marginTop: 6 }}>
            <button className="btn btn-primary" type="submit" disabled={loading}>
              {loading ? 'Creating account...' : 'Get Started'}
            </button>
          </div>
        </form>
        <div className="auth-divider">
          Already have an account?{' '}
          <Link to="/login" className="auth-link">Sign in</Link>
        </div>
      </div>
    </div>
  )
}
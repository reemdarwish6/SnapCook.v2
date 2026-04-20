import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { getDashboardSummary, getExpiringItems } from '../services/api'
import { useAuth } from '../context/AuthContext'

export default function Dashboard() {
  const { user }                = useAuth()
  const [summary, setSummary]   = useState(null)
  const [expiring, setExpiring] = useState([])

  useEffect(() => {
    getDashboardSummary().then(r => setSummary(r.data))
    getExpiringItems(3).then(r => setExpiring(r.data.items))
  }, [])

  const hour = new Date().getHours()
  const greeting = hour < 12 ? 'Good morning' : hour < 17 ? 'Good afternoon' : 'Good evening'

  return (
    <div>
      <div style={{ marginBottom: 20 }}>
        <p style={{ fontSize: '0.82rem', color: 'var(--text-muted)', fontWeight: 500 }}>
          {greeting},
        </p>
        <h1 style={{ fontSize: '1.5rem', fontWeight: 800, letterSpacing: '-0.5px',
                     color: 'var(--text)' }}>
          {user?.username}
        </h1>
      </div>

      {summary && (
        <div className="stat-grid">
          {[
            { label: 'In pantry',     value: summary.total_items,        danger: false },
            { label: 'Expiring soon', value: summary.expiring_soon,      danger: true  },
            { label: 'Expired',       value: summary.expired,            danger: true  },
            { label: 'Used this week',value: summary.consumed_this_week, danger: false },
          ].map(({ label, value, danger }) => (
            <div className="stat-card" key={label}>
              <div className="stat-value"
                style={danger && value > 0 ? { color: 'var(--danger)' } : {}}>
                {value}
              </div>
              <div className="stat-label">{label}</div>
            </div>
          ))}
        </div>
      )}

      {expiring.length > 0 && (
        <div className="card" style={{ borderLeft: '3px solid var(--warning)' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between',
                        alignItems: 'center', marginBottom: 12 }}>
            <span style={{ fontSize: '0.82rem', fontWeight: 700, color: 'var(--text-2)' }}>
              Use these up soon
            </span>
            <Link to="/recipes" style={{ fontSize: '0.75rem', color: 'var(--primary)',
                                          fontWeight: 600, textDecoration: 'none' }}>
              Get recipes →
            </Link>
          </div>
          {expiring.slice(0, 4).map(item => (
            <div key={item.id} className="item-row">
              <div>
                <div className="item-name">{item.name}</div>
                <div className="item-meta">{item.category}</div>
              </div>
              <span className={`badge badge-${item.urgency_label}`}>
                {item.days_until_expiry === 0 ? 'Today' : `${item.days_until_expiry}d`}
              </span>
            </div>
          ))}
        </div>
      )}

      <p className="section-title" style={{ marginTop: 8 }}>Quick actions</p>
      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 8 }}>
        {[
          { to: '/inventory', emoji: '📦', label: 'My Pantry',    sub: 'Track your food'  },
          { to: '/recipes',   emoji: '🍽️', label: 'Recipes',      sub: 'Waste-first picks' },
          { to: '/insights',  emoji: '📊', label: 'Insights',     sub: 'View your stats'  },
          { to: '/assistant', emoji: '🤖', label: 'AI Assistant', sub: 'Ask anything'     },
        ].map(({ to, emoji, label, sub }) => (
          <Link key={to} to={to} style={{ textDecoration: 'none' }}>
            <div className="card" style={{ padding: '14px', cursor: 'pointer' }}>
              <div style={{ fontSize: '1.5rem', marginBottom: 6 }}>{emoji}</div>
              <div style={{ fontSize: '0.85rem', fontWeight: 700, color: 'var(--text)' }}>
                {label}
              </div>
              <div style={{ fontSize: '0.72rem', color: 'var(--text-muted)', marginTop: 2 }}>
                {sub}
              </div>
            </div>
          </Link>
        ))}
      </div>
    </div>
  )
}
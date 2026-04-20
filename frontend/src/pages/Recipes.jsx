import { useEffect, useState } from 'react'
import { getRecommendations } from '../services/api'

export default function Recipes() {
  const [recs, setRecs]         = useState([])
  const [loading, setLoading]   = useState(true)
  const [expanded, setExpanded] = useState(null)

  useEffect(() => {
    getRecommendations(15).then(r => setRecs(r.data.recommendations)).finally(() => setLoading(false))
  }, [])

  if (loading) return <p style={{ color:'var(--text-muted)' }}>Loading recipes...</p>

  return (
    <div>
      <h1 className="page-title">Recipe Recommendations</h1>
      <p style={{ fontSize:'0.85rem', color:'var(--text-muted)', marginBottom:16 }}>
        Ranked by waste-first score — recipes using your most urgent ingredients appear first.
      </p>

      {recs.length === 0 && (
        <div className="card" style={{ textAlign:'center', color:'var(--text-muted)' }}>
          <p style={{ fontSize:'2rem' }}>🍽️</p>
          <p>Add ingredients to your pantry to get personalised recommendations!</p>
        </div>
      )}

      {recs.map((rec, i) => (
        <div key={rec.recipe.id} className="card" style={{ cursor:'pointer' }}
          onClick={() => setExpanded(expanded===i ? null : i)}>
          <div style={{ display:'flex', justifyContent:'space-between', alignItems:'flex-start' }}>
            <div style={{ flex:1 }}>
              <div style={{ fontWeight:700, fontSize:'1rem' }}>{rec.recipe.name}</div>
              <div style={{ fontSize:'0.78rem', color:'var(--text-muted)', marginTop:3 }}>
                {rec.recipe.cuisine} · {rec.recipe.prep_time_mins + rec.recipe.cook_time_mins} min
              </div>
              <div style={{ marginTop:6, display:'flex', gap:6, flexWrap:'wrap' }}>
                <span style={{ fontSize:'0.72rem', background:'#d1e7dd', color:'#0a3622', padding:'2px 8px', borderRadius:10 }}>
                  {rec.matched_count}/{rec.matched_count + rec.missing_count} ingredients
                </span>
                {rec.waste_impact > 0 && (
                  <span style={{ fontSize:'0.72rem', background:'#fff3cd', color:'#664d03', padding:'2px 8px', borderRadius:10 }}>
                    Uses {rec.waste_impact} expiring item(s)
                  </span>
                )}
              </div>
            </div>
            <div style={{ textAlign:'right' }}>
              <div style={{ fontSize:'1.1rem', fontWeight:700, color:'var(--primary)' }}>
                {Math.round(rec.match_ratio * 100)}%
              </div>
              <div style={{ fontSize:'0.7rem', color:'var(--text-muted)' }}>match</div>
            </div>
          </div>

          {expanded === i && (
            <div style={{ marginTop:14, borderTop:'1px solid var(--border)', paddingTop:12 }}>
              <p style={{ fontSize:'0.85rem', marginBottom:10 }}>{rec.recipe.description}</p>
              <h4 style={{ fontSize:'0.88rem', marginBottom:6 }}>Ingredients you have:</h4>
              {rec.matched_ingredients.map((m,j) => (
                <div key={j} style={{ fontSize:'0.8rem', padding:'3px 0',
                  color: m.urgency==='urgent' ? 'var(--danger)' : 'var(--success)' }}>
                  ✓ {m.inventory_name}{m.days_until_expiry!=null && ` (${m.days_until_expiry}d left)`}
                </div>
              ))}
              {rec.missing_ingredients.length > 0 && (
                <>
                  <h4 style={{ fontSize:'0.88rem', margin:'8px 0 6px' }}>Still needed:</h4>
                  {rec.missing_ingredients.map((m,j) => (
                    <div key={j} style={{ fontSize:'0.8rem', color:'var(--text-muted)' }}>✗ {m}</div>
                  ))}
                </>
              )}
              {rec.recipe.instructions && (
                <div style={{ marginTop:12, background:'var(--bg)', borderRadius:8, padding:12 }}>
                  <h4 style={{ fontSize:'0.88rem', marginBottom:6 }}>Instructions:</h4>
                  <p style={{ fontSize:'0.82rem', lineHeight:1.6 }}>{rec.recipe.instructions}</p>
                </div>
              )}
            </div>
          )}
        </div>
      ))}
    </div>
  )
}
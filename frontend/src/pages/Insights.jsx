import { useEffect, useState } from 'react'
import { BarChart, Bar, XAxis, YAxis, Tooltip, PieChart, Pie, Cell, ResponsiveContainer } from 'recharts'
import { getCategoryBreakdown, getExpiryTimeline, getWasteInsights, exportInventoryCSV } from '../services/api'
import toast from 'react-hot-toast'

const COLOURS = ['#20807D','#28a745','#ffc107','#dc3545','#6c757d','#0dcaf0','#fd7e14']

export default function Insights() {
  const [categories, setCategories] = useState([])
  const [timeline, setTimeline]     = useState([])
  const [waste, setWaste]           = useState(null)

  useEffect(() => {
    getCategoryBreakdown().then(r => setCategories(r.data))
    getExpiryTimeline(14).then(r => setTimeline(r.data))
    getWasteInsights().then(r => setWaste(r.data))
  }, [])

  const handleExport = async () => {
    try {
      const res = await exportInventoryCSV()
      const url = window.URL.createObjectURL(new Blob([res.data]))
      const a = document.createElement('a')
      a.href = url; a.download = 'snapcook_inventory.csv'; a.click()
      toast.success('CSV downloaded!')
    } catch { toast.error('Export failed.') }
  }

  return (
    <div>
      <div style={{ display:'flex', justifyContent:'space-between', alignItems:'center', marginBottom:16 }}>
        <h1 className="page-title" style={{ margin:0 }}>Insights</h1>
        <button onClick={handleExport} style={{ background:'var(--primary)', color:'white',
          border:'none', padding:'8px 14px', borderRadius:8, cursor:'pointer',
          fontSize:'0.82rem', fontWeight:600 }}>
          Export CSV
        </button>
      </div>

      {waste && !waste.message && (
        <div className="card">
          <h3 style={{ marginBottom:12, fontSize:'0.95rem' }}>Waste Summary</h3>
          <div className="stat-grid">
            {[
              { label:'Total Tracked', value:waste.total_tracked,         colour:false      },
              { label:'Consumed',      value:waste.consumed_successfully,  colour:'success'  },
              { label:'Wasted',        value:waste.expired_wasted,         colour:'danger'   },
              { label:'Waste Rate',    value:`${waste.waste_rate_pct}%`,   colour:false      },
            ].map(({ label, value, colour }) => (
              <div className="stat-card" key={label}>
                <div className="stat-value" style={
                  colour==='success' ? { color:'var(--success)' }
                  : colour==='danger' ? { color:'var(--danger)' } : {}}>
                  {value}
                </div>
                <div className="stat-label">{label}</div>
              </div>
            ))}
          </div>
          {waste.top_waste_category && (
            <p style={{ fontSize:'0.82rem', color:'var(--text-muted)', marginTop:8 }}>
              Most wasted category: <strong>{waste.top_waste_category}</strong>
            </p>
          )}
        </div>
      )}

      {categories.length > 0 && (
        <div className="card">
          <h3 style={{ marginBottom:12, fontSize:'0.95rem' }}>Category Breakdown</h3>
          <ResponsiveContainer width="100%" height={200}>
            <PieChart>
              <Pie data={categories} dataKey="count" nameKey="category"
                cx="50%" cy="50%" outerRadius={75} label={({ category }) => category}>
                {categories.map((_,i) => <Cell key={i} fill={COLOURS[i % COLOURS.length]} />)}
              </Pie>
              <Tooltip />
            </PieChart>
          </ResponsiveContainer>
        </div>
      )}

      {timeline.length > 0 && (
        <div className="card">
          <h3 style={{ marginBottom:12, fontSize:'0.95rem' }}>Expiry Timeline (14 days)</h3>
          <ResponsiveContainer width="100%" height={180}>
            <BarChart data={timeline} margin={{ top:0, right:0, left:-20, bottom:0 }}>
              <XAxis dataKey="name" tick={{ fontSize:10 }} />
              <YAxis tick={{ fontSize:10 }} />
              <Tooltip />
              <Bar dataKey="days" fill="var(--primary)" radius={[4,4,0,0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      )}

      {waste?.message && (
        <div className="card" style={{ textAlign:'center', color:'var(--text-muted)' }}>
          <p style={{ fontSize:'2rem' }}>📊</p>
          <p>{waste.message}</p>
        </div>
      )}
    </div>
  )
}
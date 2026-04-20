import { useEffect, useState } from "react"
import {
  getInventory, addInventoryItem, consumeItem,
  deleteItem, lookupBarcode, detectFood,
} from "../services/api"
import BarcodeScanner from "../components/BarcodeScanner"
import toast from "react-hot-toast"

const CATEGORIES = ["Produce","Dairy","Meat","Fish","Bakery","Pantry","Frozen","Drinks","Condiments","Other"]
const UNITS = ["item","g","kg","ml","L","pack","slice","tbsp","cup"]

export default function Inventory() {
  const [items, setItems] = useState([])
  const [tab, setTab] = useState("list")
  const [form, setForm] = useState({ name:"", quantity:1, unit:"item", category:"Other", expiry_date:"" })
  const [barcode, setBarcode] = useState("")
  const [showCamera, setShowCamera] = useState(false)
  const [detections, setDetections] = useState([])
  const [imageFile, setImageFile] = useState(null)
  const [loading, setLoading] = useState(false)

  const load = () => getInventory().then(r => setItems(r.data.items))
  useEffect(() => { load() }, [])

  const handleAddManual = async e => {
    e.preventDefault()
    try {
      await addInventoryItem({ ...form, source: "manual" })
      toast.success(form.name + " added!")
      setForm({ name:"", quantity:1, unit:"item", category:"Other", expiry_date:"" })
      load()
      setTab("list")
    } catch (err) { toast.error((err.response && err.response.data && err.response.data.error) || "Failed to add item.") }
  }

  const handleBarcodeDetected = async code => {
    setShowCamera(false)
    setBarcode(code)
    setLoading(true)
    try {
      const res = await lookupBarcode(code)
      setForm({ name: res.data.product_name || "", quantity:1, unit:"item", category: res.data.category || "Other", expiry_date:"" })
      toast.success("Found: " + res.data.product_name)
      setTab("add")
    } catch (err) {
      toast.error((err.response && err.response.data && err.response.data.error) || "Product not found.")
    } finally { setLoading(false) }
  }

  const handleManualBarcode = async () => {
    if (!barcode.trim()) return
    await handleBarcodeDetected(barcode.trim())
  }

  const handleImageDetect = async () => {
    if (!imageFile) return
    setLoading(true)
    const fd = new FormData()
    fd.append("image", imageFile)
    try {
      const res = await detectFood(fd)
      setDetections(res.data.detections)
      if (res.data.count === 0) toast("No items detected. Try a clearer photo.", { icon: "?" })
      else toast.success("Detected " + res.data.count + " item(s)")
    } catch { toast.error("Detection failed.") }
    finally { setLoading(false) }
  }

  const handleSaveDetection = async label => {
    try {
      await addInventoryItem({ name: label, source: "image", quantity:1, unit:"item" })
      toast.success(label + " added!")
      load()
    } catch { toast.error("Failed to save.") }
  }

  const TABS = [
    { id:"list", label:"Items" },
    { id:"add", label:"Manual" },
    { id:"barcode", label:"Barcode" },
    { id:"image", label:"AI Scan" },
  ]

  return (
    <div>
      {showCamera && (
        <BarcodeScanner onDetected={handleBarcodeDetected} onClose={() => setShowCamera(false)} />
      )}

      <h1 className="page-title">My Pantry</h1>

      <div className="tab-bar">
        {TABS.map(({ id, label }) => (
          <button key={id} className={"tab-btn" + (tab === id ? " active" : "")} onClick={() => setTab(id)}>
            {label}
          </button>
        ))}
      </div>

      {tab === "list" && (
        <div>
          {items.length === 0 ? (
            <div className="empty-state">
              <div className="empty-icon">?</div>
              <div className="empty-text">Your pantry is empty. Add items to get started.</div>
            </div>
          ) : (
            <div className="card" style={{ padding: "4px 16px" }}>
              {items.map(item => (
                <div key={item.id} className="item-row">
                  <div style={{ flex: 1 }}>
                    <div className="item-name">{item.name}</div>
                    <div className="item-meta">
                      {item.quantity} {item.unit} - {item.category}
                      {item.expiry_date && " - " + item.expiry_date}
                    </div>
                  </div>
                  <div className="item-actions">
                    <span className={"badge badge-" + item.urgency_label}>
                      {item.urgency_label === "expired" ? "Expired" : item.days_until_expiry != null ? item.days_until_expiry + "d" : "-"}
                    </span>
                    <button className="action-btn used" onClick={() => consumeItem(item.id).then(() => { toast.success("Used!"); load() })}>Used</button>
                    <button className="action-btn delete" onClick={() => deleteItem(item.id).then(() => { toast.success("Deleted"); load() })}>x</button>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      )}

      {tab === "add" && (
        <div className="card">
          <p className="section-title" style={{ marginBottom: 14 }}>Add manually</p>
          <form onSubmit={handleAddManual}>
            <div className="form-group">
              <label className="form-label">Item name</label>
              <input className="form-input" type="text" required placeholder="e.g. Chicken Breast"
                value={form.name} onChange={e => setForm({...form, name:e.target.value})} />
            </div>
            <div style={{ display:"grid", gridTemplateColumns:"1fr 1fr", gap:10 }}>
              <div className="form-group">
                <label className="form-label">Quantity</label>
                <input className="form-input" type="number" min="0.1" step="0.1"
                  value={form.quantity} onChange={e => setForm({...form, quantity:e.target.value})} />
              </div>
              <div className="form-group">
                <label className="form-label">Unit</label>
                <select className="form-input" value={form.unit} onChange={e => setForm({...form, unit:e.target.value})}>
                  {UNITS.map(u => <option key={u} value={u}>{u}</option>)}
                </select>
              </div>
            </div>
            <div className="form-group">
              <label className="form-label">Category</label>
              <select className="form-input" value={form.category} onChange={e => setForm({...form, category:e.target.value})}>
                {CATEGORIES.map(c => <option key={c} value={c}>{c}</option>)}
              </select>
            </div>
            <div className="form-group">
              <label className="form-label">Expiry date</label>
              <input className="form-input" type="date" value={form.expiry_date}
                onChange={e => setForm({...form, expiry_date:e.target.value})} />
            </div>
            <button type="submit" className="btn btn-primary">Add to pantry</button>
          </form>
        </div>
      )}

      {tab === "barcode" && (
        <div>
          <div className="card">
            <p className="section-title" style={{ marginBottom: 12 }}>Scan with camera</p>
            <button className="btn btn-primary" onClick={() => setShowCamera(true)} style={{ marginBottom: 16 }}>
              Open Camera Scanner
            </button>
            <p className="section-title" style={{ marginBottom: 10 }}>Or enter manually</p>
            <div className="form-group">
              <label className="form-label">Barcode number</label>
              <input className="form-input" type="text" placeholder="e.g. 5000159475205"
                value={barcode} onChange={e => setBarcode(e.target.value)}
                onKeyDown={e => e.key === "Enter" && handleManualBarcode()} />
            </div>
            <button className="btn btn-outline" onClick={handleManualBarcode} disabled={loading}>
              {loading ? "Looking up..." : "Look up product"}
            </button>
          </div>
          <div className="card-flat" style={{ fontSize:"0.78rem", color:"var(--text-muted)" }}>
            The app checks its local cache first, then queries Open Food Facts.
          </div>
        </div>
      )}

      {tab === "image" && (
        <div>
          <div className="card">
            <p className="section-title" style={{ marginBottom: 12 }}>AI food detection</p>
            <p style={{ fontSize:"0.82rem", color:"var(--text-muted)", marginBottom:14 }}>
              Upload a photo. The YOLO model identifies items you confirm before saving.
            </p>
            <label style={{ display:"block", padding:"20px", border:"2px dashed var(--border)",
                            borderRadius:10, textAlign:"center", cursor:"pointer",
                            marginBottom:12, color:"var(--text-muted)", fontSize:"0.85rem" }}>
              {imageFile ? imageFile.name : "Tap to choose photo or take a picture"}
              <input type="file" accept="image/*" capture="environment" style={{ display:"none" }}
                onChange={e => { setImageFile(e.target.files[0]); setDetections([]) }} />
            </label>
            {imageFile && (
              <img src={URL.createObjectURL(imageFile)} alt="Preview"
                style={{ width:"100%", borderRadius:10, marginBottom:12, maxHeight:180, objectFit:"cover" }} />
            )}
            <button className="btn btn-primary" onClick={handleImageDetect} disabled={loading || !imageFile}>
              {loading ? "Scanning..." : "Detect food items"}
            </button>
          </div>

          {detections.length > 0 && (
            <div className="card">
              <p className="section-title" style={{ marginBottom: 12 }}>Detected - tap to add</p>
              {detections.some(d => d.is_rotten) && (
                <div style={{ background:"#FEF3C7", border:"1px solid #F59E0B", borderRadius:8,
                              padding:"10px 12px", marginBottom:12, fontSize:"0.82rem", color:"#92400E" }}>
                  Some items appear to be spoiled. Review before adding.
                </div>
              )}
              {detections.map((d, i) => (
                <div key={i} className="item-row">
                  <div>
                    <div className="item-name" style={{ textTransform:"capitalize", color: d.is_rotten ? "var(--danger)" : "var(--text)" }}>
                      {d.name}
                      {d.is_rotten && (
                        <span style={{ marginLeft:6, fontSize:"0.7rem", background:"var(--danger-light)",
                                       color:"#B71C1C", padding:"2px 6px", borderRadius:4, fontWeight:600 }}>
                          Spoiled
                        </span>
                      )}
                      {d.freshness === "fresh" && (
                        <span style={{ marginLeft:6, fontSize:"0.7rem", background:"var(--success-light)",
                                       color:"#065F46", padding:"2px 6px", borderRadius:4, fontWeight:600 }}>
                          Fresh
                        </span>
                      )}
                    </div>
                    <div className="item-meta">{d.confidence_pct} confidence</div>
                  </div>
                  {!d.is_rotten ? (
                    <button onClick={() => handleSaveDetection(d.name)}
                      style={{ padding:"6px 14px", background:"var(--primary)", color:"white",
                               border:"none", borderRadius:8, cursor:"pointer", fontSize:"0.8rem", fontWeight:600 }}>
                      + Add
                    </button>
                  ) : (
                    <span style={{ fontSize:"0.75rem", color:"var(--text-muted)", fontStyle:"italic" }}>Discard</span>
                  )}
                </div>
              ))}
            </div>
          )}
        </div>
      )}
    </div>
  )
}

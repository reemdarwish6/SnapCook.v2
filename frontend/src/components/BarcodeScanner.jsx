import { useEffect, useRef, useState } from "react"

export default function BarcodeScanner({ onDetected, onClose }) {
  const videoRef = useRef(null)
  const [error, setError] = useState(null)
  const [detected, setDetected] = useState(false)
  const streamRef = useRef(null)

  useEffect(() => {
    async function startCamera() {
      try {
        const stream = await navigator.mediaDevices.getUserMedia({
          video: { facingMode: "environment" }
        })
        streamRef.current = stream
        if (videoRef.current) {
          videoRef.current.srcObject = stream
        }
      } catch (e) {
        setError("Camera access denied. Please allow camera permissions.")
      }
    }
    startCamera()
    return () => {
      if (streamRef.current) {
        streamRef.current.getTracks().forEach(function(t) { t.stop() })
      }
    }
  }, [])

  const handleManualEntry = function() {
    const code = prompt("Enter barcode number manually:")
    if (code && code.trim()) {
      onDetected(code.trim())
    }
  }

  return (
    <div className="scanner-overlay">
      <div className="scanner-frame">
        <video ref={videoRef} autoPlay playsInline muted style={{ width:"100%" }} />
        <div style={{ position:"absolute", inset:0, pointerEvents:"none" }}>
          {[
            { top:12, left:12, borderTop:"3px solid white", borderLeft:"3px solid white" },
            { top:12, right:12, borderTop:"3px solid white", borderRight:"3px solid white" },
            { bottom:12, left:12, borderBottom:"3px solid white", borderLeft:"3px solid white" },
            { bottom:12, right:12, borderBottom:"3px solid white", borderRight:"3px solid white" },
          ].map(function(s, i) {
            return <div key={i} style={{ position:"absolute", width:28, height:28, ...s }} />
          })}
        </div>
      </div>

      {error ? (
        <p style={{ color:"#ff6b6b", marginTop:16, textAlign:"center", fontSize:"0.85rem", maxWidth:280 }}>
          {error}
        </p>
      ) : (
        <p style={{ color:"rgba(255,255,255,0.7)", marginTop:14, fontSize:"0.82rem", textAlign:"center" }}>
          Camera active. Enter barcode manually below.
        </p>
      )}

      <button onClick={handleManualEntry} style={{
        marginTop:16, padding:"12px 32px", background:"var(--primary)",
        color:"white", border:"none", borderRadius:12, cursor:"pointer",
        fontSize:"0.88rem", fontWeight:600
      }}>
        Enter Barcode Manually
      </button>

      <button onClick={onClose} style={{
        marginTop:10, padding:"10px 32px", background:"rgba(255,255,255,0.15)",
        color:"white", border:"1px solid rgba(255,255,255,0.3)", borderRadius:12,
        cursor:"pointer", fontSize:"0.88rem", fontWeight:600
      }}>
        Cancel
      </button>
    </div>
  )
}

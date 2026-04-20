import { useState, useRef } from "react"
import { nlpQuery } from "../services/api"
import toast from "react-hot-toast"

const SUGGESTIONS = [
  "What is expiring soon?",
  "What can I cook with chicken?",
  "How many items do I have?",
  "How should I store avocado?",
  "What have I wasted?",
]

export default function Assistant() {
  const [input, setInput] = useState("")
  const [messages, setMessages] = useState([{
    role: "assistant",
    text: "Hi! Ask me about your pantry, storage tips, or recipe ideas.",
  }])
  const [loading, setLoading] = useState(false)
  const [listening, setListening] = useState(false)
  const bottomRef = useRef(null)

  const scrollToBottom = () =>
    setTimeout(() => bottomRef.current && bottomRef.current.scrollIntoView({ behavior: "smooth" }), 50)

  const send = async function(text) {
    const query = (text || input).trim()
    if (!query) return
    setMessages(function(m) { return [...m, { role: "user", text: query }] })
    setInput("")
    setLoading(true)
    scrollToBottom()
    try {
      const res = await nlpQuery(query)
      setMessages(function(m) { return [...m, { role: "assistant", text: res.data.response, intent: res.data.intent }] })
    } catch {
      setMessages(function(m) { return [...m, { role: "assistant", text: "Sorry, something went wrong. Please try again." }] })
    } finally {
      setLoading(false)
      scrollToBottom()
    }
  }

  const startVoice = function() {
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition
    if (!SpeechRecognition) {
      toast.error("Voice input requires Chrome or Edge browser.")
      return
    }
    const recognition = new SpeechRecognition()
    recognition.lang = "en-GB"
    recognition.interimResults = false
    recognition.maxAlternatives = 1
    recognition.onstart = function() { setListening(true) }
    recognition.onend = function() { setListening(false) }
    recognition.onerror = function() { setListening(false); toast.error("Could not hear you. Try again.") }
    recognition.onresult = function(event) {
      const transcript = event.results[0][0].transcript
      setInput(transcript)
      setTimeout(function() { send(transcript) }, 200)
    }
    recognition.start()
  }

  const INTENT_LABELS = {
    EXPIRY_QUERY: "Expiry check",
    COOK_QUERY: "Recipe ideas",
    COUNT_QUERY: "Inventory count",
    STORAGE_QUERY: "Storage advice",
    WASTE_QUERY: "Waste tracking",
    UNKNOWN: null,
  }

  return (
    <div style={{ display:"flex", flexDirection:"column", height:"calc(100vh - 130px)" }}>
      <h1 className="page-title">AI Assistant</h1>

      <div style={{ display:"flex", gap:6, overflowX:"auto", marginBottom:14, paddingBottom:4 }}>
        {SUGGESTIONS.map(function(s) {
          return (
            <button key={s} className="chip" onClick={function() { send(s) }}>{s}</button>
          )
        })}
      </div>

      <div style={{ flex:1, overflowY:"auto", display:"flex", flexDirection:"column", gap:10 }}>
        {messages.map(function(m, i) {
          return (
            <div key={i} style={{ display:"flex", justifyContent: m.role === "user" ? "flex-end" : "flex-start" }}>
              <div style={{ maxWidth:"82%", padding:"10px 14px", fontSize:"0.88rem", lineHeight:1.55 }}
                className={m.role === "user" ? "bubble-user" : "bubble-ai"}>
                {m.text}
                {m.intent && INTENT_LABELS[m.intent] && (
                  <div style={{ fontSize:"0.65rem", opacity:0.6, marginTop:5, fontWeight:600 }}>
                    {INTENT_LABELS[m.intent].toUpperCase()}
                  </div>
                )}
              </div>
            </div>
          )
        })}
        {loading && (
          <div style={{ display:"flex", justifyContent:"flex-start" }}>
            <div className="bubble-ai" style={{ padding:"10px 16px", fontSize:"0.85rem", color:"var(--text-muted)" }}>
              Thinking...
            </div>
          </div>
        )}
        <div ref={bottomRef} />
      </div>

      <div style={{ display:"flex", gap:8, paddingTop:8, alignItems:"center" }}>
        <button
          onClick={startVoice}
          className={"btn-icon" + (listening ? " active btn-voice-active" : "")}
          title={listening ? "Listening..." : "Tap to speak"}
          style={{ flexShrink:0, width:44, height:44, fontSize:"1.1rem" }}>
          {listening ? "..." : "mic"}
        </button>

        <input className="form-input" placeholder="Ask about your pantry..."
          value={input}
          onChange={function(e) { setInput(e.target.value) }}
          onKeyDown={function(e) { if (e.key === "Enter") send() }}
          style={{ flex:1, margin:0 }} />

        <button
          onClick={function() { send() }}
          disabled={loading || !input.trim()}
          style={{ flexShrink:0, width:44, height:44, background:"var(--primary)",
                   border:"none", borderRadius:10, cursor:"pointer",
                   display:"flex", alignItems:"center", justifyContent:"center",
                   opacity: (!input.trim() || loading) ? 0.4 : 1,
                   fontSize:"1rem", color:"white" }}>
          send
        </button>
      </div>

      {listening && (
        <p style={{ textAlign:"center", fontSize:"0.78rem", color:"var(--primary)", marginTop:6, fontWeight:600 }}>
          Listening...
        </p>
      )}
    </div>
  )
}

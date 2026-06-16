import { useState, useEffect } from "react"

export default function SetupPage({ onKeySet }) {
  const [key, setKey] = useState("")
  const [status, setStatus] = useState(null)
  const [saved, setSaved] = useState(false)

  useEffect(() => {
    const existing = localStorage.getItem("groq_api_key")
    if (existing) {
      setKey(existing)
      setSaved(true)
      setStatus("valid")
    }
  }, [])

  function saveKey() {
    if (!key.trim()) return
    localStorage.setItem("groq_api_key", key.trim())
    setStatus("valid")
    setSaved(true)
    if (onKeySet) onKeySet(key.trim())
  }

  function clearKey() {
    localStorage.removeItem("groq_api_key")
    setKey("")
    setSaved(false)
    setStatus(null)
  }

  return (
    <div className="max-w-xl mx-auto py-12">
      <div className="mb-8">
        <h1 className="text-2xl font-bold text-white mb-2">Connect Free AI</h1>
        <p className="text-slate-400">
          This app uses <strong className="text-white">Groq</strong> — a free AI service powered by Llama 3.
          Your key is stored only in your browser and never sent to our servers.
        </p>
      </div>

      <div className="bg-slate-800 rounded-xl p-6 mb-6 space-y-4">
        <h2 className="text-white font-semibold mb-3">Get your free API key (2 min)</h2>
        <div className="flex gap-3 items-start">
          <span className="bg-indigo-600 text-white text-xs font-bold rounded-full w-6 h-6 flex items-center justify-center flex-shrink-0 mt-0.5">1</span>
          <div>
            <p className="text-slate-300 text-sm">Go to <a href="https://console.groq.com" target="_blank" rel="noreferrer" className="text-indigo-400 underline">console.groq.com</a></p>
            <p className="text-slate-500 text-xs">Sign up free — no credit card needed</p>
          </div>
        </div>
        <div className="flex gap-3 items-start">
          <span className="bg-indigo-600 text-white text-xs font-bold rounded-full w-6 h-6 flex items-center justify-center flex-shrink-0 mt-0.5">2</span>
          <div>
            <p className="text-slate-300 text-sm">Click <strong className="text-white">API Keys</strong> → <strong className="text-white">Create API Key</strong></p>
            <p className="text-slate-500 text-xs">Give it any name, e.g. "interview-coach"</p>
          </div>
        </div>
        <div className="flex gap-3 items-start">
          <span className="bg-indigo-600 text-white text-xs font-bold rounded-full w-6 h-6 flex items-center justify-center flex-shrink-0 mt-0.5">3</span>
          <div>
            <p className="text-slate-300 text-sm">Copy the key and paste it below</p>
            <p className="text-slate-500 text-xs">Free tier: 14,400 requests/day — more than enough</p>
          </div>
        </div>
      </div>

      <div className="space-y-3">
        <input
          type="password"
          value={key}
          onChange={e => { setKey(e.target.value); setStatus(null); setSaved(false) }}
          placeholder="gsk_xxxxxxxxxxxxxxxxxxxx"
          className="w-full bg-slate-800 border border-slate-600 rounded-lg px-4 py-3 text-white placeholder-slate-500 focus:outline-none focus:border-indigo-500 font-mono text-sm"
        />

        <div className="flex gap-3">
          <button
            onClick={saveKey}
            disabled={!key.trim()}
            className="flex-1 bg-indigo-600 hover:bg-indigo-500 disabled:bg-slate-700 disabled:text-slate-500 text-white font-semibold py-2.5 rounded-lg transition-colors"
          >
            {saved ? "Key Saved ✓" : "Save Key"}
          </button>
          {saved && (
            <button
              onClick={clearKey}
              className="px-4 bg-slate-700 hover:bg-slate-600 text-slate-300 rounded-lg transition-colors text-sm"
            >
              Clear
            </button>
          )}
        </div>

        {status === "valid" && (
          <div className="flex items-center gap-2 text-green-400 text-sm">
            ✓ Key saved! Go to My Prep to generate questions.
          </div>
        )}
      </div>

      <div className="mt-6 p-4 bg-slate-800/50 rounded-lg border border-slate-700">
        <p className="text-slate-400 text-xs">
          🔒 <strong className="text-slate-300">Privacy:</strong> Your API key stays in your browser only.
          Your resume and answers go directly to Groq and are never stored on our servers.
        </p>
      </div>
    </div>
  )
}
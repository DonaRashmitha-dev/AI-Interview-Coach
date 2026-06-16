import React, { useState, useEffect } from 'react'
import { questionsApi, mockApi } from '../lib/api.js'
export default function MockPage() {
  const [step, setStep] = useState('setup')
  const [questions, setQuestions] = useState([])
  const [selectedId, setSelectedId] = useState('')
  const [session, setSession] = useState(null)
  const [code, setCode] = useState('def solution():\n    pass\n')
  const [timeLeft, setTimeLeft] = useState(0)
  const [followUp, setFollowUp] = useState(null)
  const [result, setResult] = useState(null)
  const [loading, setLoading] = useState(false)
  useEffect(() => { questionsApi.list({ page_size: 50 }).then(r => setQuestions(r.data.questions || [])) }, [])
  useEffect(() => {
    if (!session || timeLeft <= 0) return
    const t = setInterval(() => setTimeLeft(p => { if (p<=1){clearInterval(t);return 0} return p-1 }), 1000)
    return () => clearInterval(t)
  }, [session, timeLeft])
  const fmt = s => `${String(Math.floor(s/60)).padStart(2,'0')}:${String(s%60).padStart(2,'0')}`
  const start = async () => { setLoading(true); try { const r = await mockApi.start({ question_id: parseInt(selectedId), duration_minutes: 45 }); setSession(r.data); setTimeLeft(r.data.time_remaining); setStep('active') } catch { alert('Failed') } finally { setLoading(false) } }
  const submit = async () => { setLoading(true); try { const r = await mockApi.answer({ session_id: session.session_id, code }); setFollowUp(r.data.follow_up_question); setTimeLeft(r.data.time_remaining) } catch { alert('Failed') } finally { setLoading(false) } }
  const end = async () => { setLoading(true); try { const r = await mockApi.end({ session_id: session.session_id }); setResult(r.data); setStep('review') } catch { alert('Failed') } finally { setLoading(false) } }
  if (step==='setup') return (<div className="max-w-lg mx-auto space-y-6"><h1 className="text-2xl font-bold text-white">Mock Interview</h1><div className="card space-y-4"><select value={selectedId} onChange={e=>setSelectedId(e.target.value)} className="input-field"><option value="">Select a question...</option>{questions.map(q=><option key={q.id} value={q.id}>[{q.difficulty}] {q.title}</option>)}</select><button onClick={start} disabled={!selectedId||loading} className="btn-primary w-full">{loading?'Starting...':'Start (45 min)'}</button></div></div>)
  if (step==='active') return (<div className="space-y-4"><div className="card flex justify-between items-center"><h2 className="text-white font-semibold">{session?.question?.title}</h2><span className={`text-3xl font-mono font-bold ${timeLeft<300?'text-red-400':'text-white'}`}>{fmt(timeLeft)}</span></div><div className="card"><p className="text-slate-300 text-sm">{session?.question?.problem_statement}</p></div><div className="card space-y-4"><textarea value={code} onChange={e=>setCode(e.target.value)} rows={12} className="input-field font-mono text-sm" /><div className="flex gap-3"><button onClick={submit} disabled={loading} className="btn-primary flex-1">{loading?'...':'Submit'}</button><button onClick={end} className="btn-secondary">End</button></div></div>{followUp&&<div className="card border-l-4 border-indigo-500"><p className="text-indigo-400 text-sm font-medium mb-1">Follow-Up</p><p className="text-white">{followUp}</p></div>}</div>)
  if (step==='review'&&result) return (<div className="max-w-2xl mx-auto space-y-6"><h1 className="text-2xl font-bold text-white text-center">Complete</h1><div className="card text-center"><p className="text-5xl font-bold text-indigo-400">{result.final_verdict}</p><p className="text-slate-400 mt-2">Score: {result.overall_score}/10</p></div><div className="card"><p className="text-slate-300">{result.recommendation}</p></div><button onClick={()=>setStep('setup')} className="btn-primary w-full">New Interview</button></div>)
  return null
}

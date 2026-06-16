import React, { useEffect, useState } from 'react'
import { useSearchParams } from 'react-router-dom'
import { questionsApi, reviewApi } from '../lib/api.js'
export default function ReviewPage() {
  const [params] = useSearchParams()
  const [questions, setQuestions] = useState([])
  const [selectedId, setSelectedId] = useState(params.get('id') || '')
  const [question, setQuestion] = useState(null)
  const [code, setCode] = useState('def solution():\n    pass\n')
  const [result, setResult] = useState(null)
  const [loading, setLoading] = useState(false)
  useEffect(() => { questionsApi.list({ page_size: 50 }).then(r => setQuestions(r.data.questions || [])) }, [])
  useEffect(() => { if (selectedId) questionsApi.get(selectedId).then(r => setQuestion(r.data)) }, [selectedId])
  const submit = async () => {
    setLoading(true); setResult(null)
    try { const r = await reviewApi.submit({ question_id: parseInt(selectedId), code }); setResult(r.data.feedback) }
    catch { alert('Review failed. Is Ollama running?') } finally { setLoading(false) }
  }
  const vc = { 'Strong Hire': 'text-green-400', 'Hire': 'text-blue-400', 'No Hire': 'text-red-400' }
  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold text-white">Code Review</h1>
      <div className="card space-y-4">
        <select value={selectedId} onChange={e => setSelectedId(e.target.value)} className="input-field">
          <option value="">Select a question...</option>
          {questions.map(q => <option key={q.id} value={q.id}>[{q.difficulty}] {q.title}</option>)}
        </select>
        {question && <p className="text-slate-300 text-sm">{question.problem_statement}</p>}
      </div>
      <div className="card space-y-4">
        <textarea value={code} onChange={e => setCode(e.target.value)} rows={12} className="input-field font-mono text-sm" />
        <button onClick={submit} disabled={loading || !selectedId} className="btn-primary w-full">{loading ? 'Analyzing...' : 'Get AI Review'}</button>
      </div>
      {result && (
        <div className="card space-y-4">
          <div className="flex justify-between items-center">
            <h2 className="text-xl font-bold text-white">Feedback</h2>
            <span className={`text-xl font-bold ${vc[result.interviewer_verdict]}`}>{result.interviewer_verdict}</span>
          </div>
          <div className="grid grid-cols-2 gap-4">
            <div className="bg-slate-900 rounded-lg p-4"><p className="text-slate-400 text-sm">Correctness</p><p className="text-2xl font-bold text-white">{result.correctness_score}/10</p></div>
            <div className="bg-slate-900 rounded-lg p-4"><p className="text-slate-400 text-sm">Code Quality</p><p className="text-2xl font-bold text-white">{result.code_quality_score}/10</p></div>
          </div>
          {result.improvement_suggestions?.length > 0 && <div><h3 className="text-white font-medium mb-2">Suggestions</h3><ul className="space-y-1">{result.improvement_suggestions.map((s,i) => <li key={i} className="text-slate-300 text-sm">* {s}</li>)}</ul></div>}
        </div>
      )}
    </div>
  )
}

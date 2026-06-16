import React, { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { questionsApi } from '../lib/api.js'
export default function QuestionsPage() {
  const [questions, setQuestions] = useState([])
  const nav = useNavigate()
  useEffect(() => { questionsApi.list({ page_size: 50 }).then(r => setQuestions(r.data.questions || [])) }, [])
  const c = { Easy: 'text-green-400', Medium: 'text-yellow-400', Hard: 'text-red-400' }
  return (
    <div className="space-y-4">
      <h1 className="text-2xl font-bold text-white">Question Bank</h1>
      {questions.map(q => (
        <div key={q.id} className="card flex items-center justify-between hover:border-indigo-500 cursor-pointer transition-colors" onClick={() => nav(`/review?id=${q.id}`)}>
          <div><h3 className="text-white font-medium">{q.title}</h3><p className="text-slate-400 text-sm">{q.category}</p></div>
          <span className={`font-medium ${c[q.difficulty]}`}>{q.difficulty}</span>
        </div>
      ))}
    </div>
  )
}

import React, { useEffect, useState } from 'react'
import { progressApi } from '../lib/api.js'
import { LineChart, Line, XAxis, YAxis, Tooltip, ResponsiveContainer } from 'recharts'
export default function ProgressPage() {
  const [stats, setStats] = useState(null)
  useEffect(() => { progressApi.stats().then(r => setStats(r.data)).catch(console.error) }, [])
  if (!stats) return <div className="text-slate-400">Loading...</div>
  const chartData = stats.recent_scores.map((s, i) => ({ attempt: i+1, score: s }))
  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold text-white">Your Progress</h1>
      <div className="grid grid-cols-3 gap-4">
        <div className="card text-center"><p className="text-3xl font-bold text-indigo-400">{stats.total_attempts}</p><p className="text-slate-400 text-sm mt-1">Total Attempts</p></div>
        <div className="card text-center"><p className="text-3xl font-bold text-indigo-400">{stats.avg_score}</p><p className="text-slate-400 text-sm mt-1">Avg Score</p></div>
        <div className="card text-center"><p className="text-3xl font-bold text-indigo-400">{stats.questions_attempted}</p><p className="text-slate-400 text-sm mt-1">Questions Done</p></div>
      </div>
      {chartData.length > 0 && <div className="card"><h2 className="text-white font-medium mb-4">Score Trend</h2><ResponsiveContainer width="100%" height={200}><LineChart data={chartData}><XAxis dataKey="attempt" stroke="#64748b" /><YAxis domain={[0,10]} stroke="#64748b" /><Tooltip contentStyle={{background:'#1e293b',border:'none'}} /><Line type="monotone" dataKey="score" stroke="#6366f1" strokeWidth={2} dot={false} /></LineChart></ResponsiveContainer></div>}
    </div>
  )
}

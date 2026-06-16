import React from 'react'
import { BrowserRouter, Routes, Route, NavLink } from 'react-router-dom'
import QuestionsPage from './pages/QuestionsPage.jsx'
import ReviewPage from './pages/ReviewPage.jsx'
import ProgressPage from './pages/ProgressPage.jsx'
import MockPage from './pages/MockPage.jsx'
import PersonalizePage from './pages/PersonalizePage.jsx'
import SetupPage from './pages/SetupPage.jsx'

function Nav() {
  const cls = ({ isActive }) => isActive ? 'text-indigo-400 font-semibold' : 'text-slate-400 hover:text-white'
  return (
    <nav className="border-b border-slate-700 bg-slate-900 px-6 py-4 flex gap-6 items-center flex-wrap">
      <span className="text-white font-bold text-lg mr-2">AI Coach</span>
      <NavLink to="/" className={cls}>Questions</NavLink>
      <NavLink to="/my-prep" className={cls}>My Prep</NavLink>
      <NavLink to="/review" className={cls}>Review</NavLink>
      <NavLink to="/progress" className={cls}>Progress</NavLink>
      <NavLink to="/mock" className={cls}>Mock Interview</NavLink>
      <NavLink to="/setup" className={cls}>⚙ Settings</NavLink>
    </nav>
  )
}

export default function App() {
  return (
    <BrowserRouter>
      <Nav />
      <main className="max-w-6xl mx-auto px-6 py-8">
        <Routes>
          <Route path="/" element={<QuestionsPage />} />
          <Route path="/my-prep" element={<PersonalizePage />} />
          <Route path="/review" element={<ReviewPage />} />
          <Route path="/progress" element={<ProgressPage />} />
          <Route path="/mock" element={<MockPage />} />
          <Route path="/setup" element={<SetupPage />} />
        </Routes>
      </main>
    </BrowserRouter>
  )
}

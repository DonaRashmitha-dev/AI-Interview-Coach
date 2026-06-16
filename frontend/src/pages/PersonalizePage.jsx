import { useState, useEffect, useRef } from "react"

const ROLE_SUGGESTIONS = [
  "Software Engineer at Google",
  "Product Manager at a startup",
  "UPSC Civil Services (IAS/IPS)",
  "Chartered Accountant articleship",
  "US Student Visa (F-1)",
  "UK Skilled Worker Visa",
  "MBA Admissions Interview",
  "BCG/McKinsey Consulting",
  "Investment Banking Analyst",
  "MBBS Admission Interview",
  "SSC CGL Government Job",
  "Data Scientist at Amazon",
  "Teacher recruitment interview",
  "Army Officer Selection",
  "PhD Admission Interview",
]

export default function PersonalizePage() {
  const [apiKey, setApiKey] = useState("")
  const [role, setRole] = useState("")
  const [company, setCompany] = useState("")
  const [jd, setJd] = useState("")
  const [resumeFile, setResumeFile] = useState(null)
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState(null)
  const [error, setError] = useState("")
  const [showSuggestions, setShowSuggestions] = useState(false)
  const [activeQuestion, setActiveQuestion] = useState(null)
  const [answer, setAnswer] = useState("")
  const [grading, setGrading] = useState(false)
  const [grade, setGrade] = useState(null)
  const fileRef = useRef()

  useEffect(() => {
    const k = localStorage.getItem("groq_api_key")
    if (k) setApiKey(k)
  }, [])

  const filtered = ROLE_SUGGESTIONS.filter(s =>
    role && s.toLowerCase().includes(role.toLowerCase()) && s !== role
  )

  async function generate() {
    if (!apiKey) {
      setError("Please set your Groq API key in Settings first")
      return
    }
    if (!role.trim()) {
      setError("Please enter your role or interview type")
      return
    }

    setLoading(true)
    setError("")
    setResult(null)
    setActiveQuestion(null)
    setGrade(null)

    const form = new FormData()
    form.append("groq_api_key", apiKey)
    form.append("role", role)
    form.append("company", company)
    form.append("job_description", jd)
    if (resumeFile) form.append("resume", resumeFile)

    try {
      const res = await fetch("http://localhost:8000/api/v1/personalize", {
        method: "POST",
        body: form,
      })
      const data = await res.json()
      if (!res.ok) throw new Error(data.detail || "Failed to generate")
      setResult(data)
    } catch (e) {
      setError(e.message)
    } finally {
      setLoading(false)
    }
  }

  async function gradeAnswer() {
    if (!answer.trim() || !activeQuestion) return
    setGrading(true)
    setGrade(null)

    const form = new FormData()
    form.append("groq_api_key", apiKey)
    form.append("question", activeQuestion.question)
    form.append("answer", answer)
    form.append("role", role)
    form.append("category", activeQuestion.category)

    try {
      const res = await fetch("http://localhost:8000/api/v1/grade-answer", {
        method: "POST",
        body: form,
      })
      const data = await res.json()
      if (!res.ok) throw new Error(data.detail || "Failed to grade")
      setGrade(data)
    } catch (e) {
      setError(e.message)
    } finally {
      setGrading(false)
    }
  }

  const diffColor = {
    Easy: "text-green-400 bg-green-900/30",
    Medium: "text-yellow-400 bg-yellow-900/30",
    Hard: "text-red-400 bg-red-900/30",
  }

  const scoreColor = (s) => {
    if (s >= 8) return "text-green-400"
    if (s >= 5) return "text-yellow-400"
    return "text-red-400"
  }

  return (
    <div className="max-w-3xl mx-auto py-8">
      <div className="mb-8">
        <h1 className="text-2xl font-bold text-white mb-1">My Prep</h1>
        <p className="text-slate-400 text-sm">
          Get personalized interview questions for any role — engineering, government, visa, consulting, medicine, and more.
        </p>
      </div>

      {!apiKey && (
        <div className="mb-6 p-4 bg-amber-900/20 border border-amber-700 rounded-xl text-amber-300 text-sm">
          ⚠️ No API key found. <a href="/setup" className="underline">Go to Settings</a> to add your free Groq key.
        </div>
      )}

      {/* Input Form */}
      <div className="bg-slate-800 rounded-xl p-6 space-y-5 mb-6">

        {/* Role - free text */}
        <div className="relative">
          <label className="block text-slate-300 text-sm font-medium mb-1.5">
            What interview are you preparing for? <span className="text-red-400">*</span>
          </label>
          <input
            type="text"
            value={role}
            onChange={e => { setRole(e.target.value); setShowSuggestions(true) }}
            onFocus={() => setShowSuggestions(true)}
            onBlur={() => setTimeout(() => setShowSuggestions(false), 150)}
            placeholder="e.g. UPSC Civil Services, Software Engineer at Google, US Visa F-1..."
            className="w-full bg-slate-700 border border-slate-600 rounded-lg px-4 py-2.5 text-white placeholder-slate-500 focus:outline-none focus:border-indigo-500 text-sm"
          />
          {showSuggestions && filtered.length > 0 && (
            <div className="absolute z-10 w-full bg-slate-700 border border-slate-600 rounded-lg mt-1 overflow-hidden shadow-xl">
              {filtered.slice(0, 5).map(s => (
                <button
                  key={s}
                  onMouseDown={() => { setRole(s); setShowSuggestions(false) }}
                  className="w-full text-left px-4 py-2 text-sm text-slate-300 hover:bg-slate-600 hover:text-white transition-colors"
                >
                  {s}
                </button>
              ))}
            </div>
          )}
          <p className="text-slate-500 text-xs mt-1">Type anything — SDE, CA, UPSC, Visa, Army, Doctor admission, MBA, etc.</p>
        </div>

        {/* Company (optional) */}
        <div>
          <label className="block text-slate-300 text-sm font-medium mb-1.5">
            Company / Organization <span className="text-slate-500 font-normal">(optional)</span>
          </label>
          <input
            type="text"
            value={company}
            onChange={e => setCompany(e.target.value)}
            placeholder="e.g. Microsoft, UPSC Board, US Embassy, IIM Ahmedabad..."
            className="w-full bg-slate-700 border border-slate-600 rounded-lg px-4 py-2.5 text-white placeholder-slate-500 focus:outline-none focus:border-indigo-500 text-sm"
          />
        </div>

        {/* Resume Upload */}
        <div>
          <label className="block text-slate-300 text-sm font-medium mb-1.5">
            Your Resume <span className="text-slate-500 font-normal">(optional — for personalized questions)</span>
          </label>
          <div
            onClick={() => fileRef.current.click()}
            className="border-2 border-dashed border-slate-600 hover:border-indigo-500 rounded-lg p-4 cursor-pointer transition-colors text-center"
          >
            {resumeFile ? (
              <div className="flex items-center justify-center gap-2 text-indigo-400">
                <span>📄</span>
                <span className="text-sm">{resumeFile.name}</span>
                <button
                  onClick={e => { e.stopPropagation(); setResumeFile(null) }}
                  className="text-slate-400 hover:text-red-400 text-xs ml-1"
                >✕</button>
              </div>
            ) : (
              <div>
                <p className="text-slate-400 text-sm">Click to upload resume</p>
                <p className="text-slate-500 text-xs mt-0.5">PDF, DOCX, or TXT</p>
              </div>
            )}
          </div>
          <input
            ref={fileRef}
            type="file"
            accept=".pdf,.docx,.txt"
            className="hidden"
            onChange={e => setResumeFile(e.target.files[0] || null)}
          />
        </div>

        {/* Job Description */}
        <div>
          <label className="block text-slate-300 text-sm font-medium mb-1.5">
            Job Description / Role Details <span className="text-slate-500 font-normal">(optional)</span>
          </label>
          <textarea
            value={jd}
            onChange={e => setJd(e.target.value)}
            placeholder="Paste the job description, exam syllabus, or any details about the interview..."
            rows={4}
            className="w-full bg-slate-700 border border-slate-600 rounded-lg px-4 py-2.5 text-white placeholder-slate-500 focus:outline-none focus:border-indigo-500 text-sm resize-none"
          />
        </div>

        {error && (
          <div className="text-red-400 text-sm bg-red-900/20 border border-red-800 rounded-lg px-4 py-2.5">
            {error}
          </div>
        )}

        <button
          onClick={generate}
          disabled={loading || !role.trim()}
          className="w-full bg-indigo-600 hover:bg-indigo-500 disabled:bg-slate-700 disabled:text-slate-500 text-white font-semibold py-3 rounded-lg transition-colors"
        >
          {loading ? (
            <span className="flex items-center justify-center gap-2">
              <svg className="animate-spin h-4 w-4" viewBox="0 0 24 24" fill="none">
                <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"/>
                <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.4 0 0 5.4 0 12h4z"/>
              </svg>
              Generating your questions...
            </span>
          ) : "Generate My Questions"}
        </button>
      </div>

      {/* Results */}
      {result && (
        <div className="space-y-4">
          {/* Summary */}
          <div className="bg-indigo-900/30 border border-indigo-700 rounded-xl p-4">
            <p className="text-indigo-300 text-sm font-medium">{result.role_summary}</p>
          </div>

          {/* Prep Advice */}
          {result.preparation_advice && (
            <div className="bg-slate-800 rounded-xl p-4">
              <h3 className="text-white font-semibold text-sm mb-2">💡 Preparation Advice</h3>
              <p className="text-slate-300 text-sm leading-relaxed">{result.preparation_advice}</p>
            </div>
          )}

          {/* Questions */}
          <h2 className="text-white font-semibold text-lg">Your {result.questions?.length} Questions</h2>

          {result.questions?.map((q, i) => (
            <div
              key={i}
              className={`bg-slate-800 rounded-xl overflow-hidden border transition-colors ${
                activeQuestion === q ? "border-indigo-500" : "border-slate-700"
              }`}
            >
              {/* Question Header */}
              <div className="p-4">
                <div className="flex items-start justify-between gap-3 mb-2">
                  <span className="text-slate-500 text-xs font-mono mt-0.5">Q{i + 1}</span>
                  <div className="flex gap-2 flex-shrink-0">
                    <span className="text-xs px-2 py-0.5 rounded-full bg-slate-700 text-slate-300">{q.category}</span>
                    <span className={`text-xs px-2 py-0.5 rounded-full font-medium ${diffColor[q.difficulty] || "text-slate-400 bg-slate-700"}`}>
                      {q.difficulty}
                    </span>
                  </div>
                </div>
                <p className="text-white font-medium text-sm leading-relaxed">{q.question}</p>

                {q.why_asked && (
                  <p className="text-slate-500 text-xs mt-2">
                    <span className="text-slate-400">Why asked:</span> {q.why_asked}
                  </p>
                )}
                {q.tip && (
                  <p className="text-indigo-400 text-xs mt-1">
                    💡 {q.tip}
                  </p>
                )}

                <button
                  onClick={() => {
                    setActiveQuestion(activeQuestion === q ? null : q)
                    setAnswer("")
                    setGrade(null)
                  }}
                  className="mt-3 text-xs text-indigo-400 hover:text-indigo-300 transition-colors"
                >
                  {activeQuestion === q ? "▲ Close practice" : "▼ Practice this question"}
                </button>
              </div>

              {/* Practice Section */}
              {activeQuestion === q && (
                <div className="border-t border-slate-700 p-4 space-y-3">
                  <textarea
                    value={answer}
                    onChange={e => setAnswer(e.target.value)}
                    placeholder="Type your answer here..."
                    rows={5}
                    className="w-full bg-slate-700 border border-slate-600 rounded-lg px-4 py-2.5 text-white placeholder-slate-500 focus:outline-none focus:border-indigo-500 text-sm resize-none"
                  />
                  <button
                    onClick={gradeAnswer}
                    disabled={!answer.trim() || grading}
                    className="bg-emerald-700 hover:bg-emerald-600 disabled:bg-slate-700 disabled:text-slate-500 text-white text-sm font-semibold px-5 py-2 rounded-lg transition-colors"
                  >
                    {grading ? "Grading..." : "Get AI Feedback"}
                  </button>

                  {/* Grade Result */}
                  {grade && (
                    <div className="bg-slate-700/50 rounded-lg p-4 space-y-3">
                      <div className="flex items-center gap-3">
                        <span className={`text-3xl font-bold ${scoreColor(grade.score)}`}>
                          {grade.score}/10
                        </span>
                        <span className={`text-sm font-medium ${scoreColor(grade.score)}`}>
                          {grade.score_label}
                        </span>
                      </div>

                      {grade.strengths?.length > 0 && (
                        <div>
                          <p className="text-green-400 text-xs font-semibold mb-1">✓ Strengths</p>
                          <ul className="space-y-0.5">
                            {grade.strengths.map((s, j) => (
                              <li key={j} className="text-slate-300 text-xs">• {s}</li>
                            ))}
                          </ul>
                        </div>
                      )}

                      {grade.improvements?.length > 0 && (
                        <div>
                          <p className="text-amber-400 text-xs font-semibold mb-1">△ Improve</p>
                          <ul className="space-y-0.5">
                            {grade.improvements.map((s, j) => (
                              <li key={j} className="text-slate-300 text-xs">• {s}</li>
                            ))}
                          </ul>
                        </div>
                      )}

                      {grade.ideal_answer_outline && (
                        <div>
                          <p className="text-slate-400 text-xs font-semibold mb-1">Ideal Answer</p>
                          <p className="text-slate-300 text-xs">{grade.ideal_answer_outline}</p>
                        </div>
                      )}

                      {grade.follow_up_questions?.length > 0 && (
                        <div>
                          <p className="text-slate-400 text-xs font-semibold mb-1">Follow-up questions</p>
                          {grade.follow_up_questions.map((fq, j) => (
                            <p key={j} className="text-slate-400 text-xs">• {fq}</p>
                          ))}
                        </div>
                      )}
                    </div>
                  )}
                </div>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  )
}

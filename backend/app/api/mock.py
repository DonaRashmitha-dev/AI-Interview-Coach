from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.db import crud
from app.schemas import MockStartRequest, MockAnswerRequest, MockEndRequest, MockSessionResponse, MockResultResponse, Question
import uuid, time

router = APIRouter(prefix="/api/v1/mock", tags=["mock"])
_sessions = {}

@router.post("/start", response_model=MockSessionResponse)
def start_mock(req: MockStartRequest, db: Session = Depends(get_db)):
    q = crud.get_question(db, req.question_id)
    if not q:
        raise HTTPException(404, "Question not found")
    sid = str(uuid.uuid4())
    _sessions[sid] = {"question": q, "start_time": time.time(), "duration": req.duration_minutes * 60, "attempts": []}
    return MockSessionResponse(session_id=sid, question=Question.model_validate(q), time_remaining=req.duration_minutes * 60)

@router.post("/answer", response_model=MockSessionResponse)
def submit_answer(req: MockAnswerRequest):
    s = _sessions.get(req.session_id)
    if not s:
        raise HTTPException(404, "Session not found")
    remaining = max(0, int(s["duration"] - (time.time() - s["start_time"])))
    s["attempts"].append(req.code)
    return MockSessionResponse(session_id=req.session_id, question=Question.model_validate(s["question"]),
                               time_remaining=remaining, follow_up_question="Can you explain your time complexity?")

@router.post("/end", response_model=MockResultResponse)
def end_mock(req: MockEndRequest):
    s = _sessions.pop(req.session_id, None)
    if not s:
        raise HTTPException(404, "Session not found")
    n = len(s["attempts"])
    score = min(10.0, 5.0 + n * 1.5)
    verdict = "Strong Hire" if score >= 8 else "Hire" if score >= 6 else "No Hire"
    return MockResultResponse(overall_score=score, final_verdict=verdict,
                              key_strengths=["Attempted the problem", "Wrote working code"],
                              key_weaknesses=["Review edge cases", "Check time complexity"],
                              recommendation="Keep practicing DSA fundamentals.")

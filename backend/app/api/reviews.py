from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.db import crud
from app.schemas import CodeReviewRequest, AttemptResponse
from app.services.review_service import ReviewService

router = APIRouter(prefix="/api/v1/review", tags=["review"])

@router.post("", response_model=AttemptResponse)
def review_code(req: CodeReviewRequest, db: Session = Depends(get_db)):
    question = crud.get_question(db, req.question_id)
    if not question:
        raise HTTPException(404, "Question not found")
    attempt = crud.create_attempt(db, req.question_id, req.code, req.language)
    try:
        svc = ReviewService.get()
        feedback = svc.review(question, req.code)
        feedback.attempt_id = attempt.id
        crud.save_feedback(db, feedback)
    except Exception as e:
        raise HTTPException(500, f"AI review failed: {e}")
    db.refresh(attempt)
    return attempt

@router.get("/history/{question_id}")
def attempt_history(question_id: int, db: Session = Depends(get_db)):
    return crud.get_attempts_for_question(db, question_id)

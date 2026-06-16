from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.db.models import AttemptModel, FeedbackModel, QuestionModel
from app.schemas import ProgressStats

router = APIRouter(prefix="/api/v1/progress", tags=["progress"])


@router.get("/stats", response_model=ProgressStats)
def stats(db: Session = Depends(get_db)):
    attempts = db.query(AttemptModel).all()
    total = len(attempts)

    scores = []
    by_role = {}
    by_category = {}
    by_difficulty = {}
    questions_seen = set()

    for a in attempts:
        questions_seen.add(a.question_id)
        q = db.query(QuestionModel).filter(QuestionModel.id == a.question_id).first()
        if q:
            by_role[q.role] = by_role.get(q.role, 0) + 1
            by_category[q.category] = by_category.get(q.category, 0) + 1
            by_difficulty[q.difficulty] = by_difficulty.get(q.difficulty, 0) + 1
        fb = db.query(FeedbackModel).filter(FeedbackModel.attempt_id == a.id).first()
        if fb and fb.correctness_score is not None:
            scores.append(float(fb.correctness_score))

    avg = round(sum(scores) / len(scores), 1) if scores else 0.0

    return ProgressStats(
        total_attempts=total,
        avg_score=avg,
        questions_attempted=len(questions_seen),
        by_role=by_role,
        by_category=by_category,
        by_difficulty=by_difficulty,
        recent_scores=scores[-10:],
    )

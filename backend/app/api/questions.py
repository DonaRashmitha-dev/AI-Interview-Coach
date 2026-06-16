from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.db import crud
from app.schemas import Question, QuestionList

router = APIRouter(prefix="/api/v1/questions", tags=["questions"])


@router.get("", response_model=QuestionList)
def list_questions(
    role: str = None,
    category: str = None,
    difficulty: str = None,
    question_type: str = None,
    interview_stage: str = None,
    company: str = None,
    page: int = 1,
    page_size: int = 20,
    db: Session = Depends(get_db),
):
    items, total = crud.get_questions(
        db, role, category, difficulty, question_type, interview_stage, company, page, page_size
    )
    return QuestionList(questions=items, total=total, page=page, page_size=page_size)


@router.get("/random", response_model=Question)
def random_question(role: str = None, company: str = None, db: Session = Depends(get_db)):
    q = crud.get_random_question(db, role, company)
    if not q:
        raise HTTPException(404, "No questions found")
    return q


@router.get("/companies")
def list_companies(db: Session = Depends(get_db)):
    return {"companies": crud.get_companies(db)}


@router.get("/roles")
def get_roles():
    from app.schemas import Role, QuestionType, InterviewStage
    return {
        "roles":           [{"value": r.value, "key": r.name} for r in Role],
        "question_types":  [{"value": t.value, "key": t.name} for t in QuestionType],
        "interview_stages":[{"value": s.value, "key": s.name} for s in InterviewStage],
    }


@router.get("/{question_id}", response_model=Question)
def get_question(question_id: int, db: Session = Depends(get_db)):
    q = crud.get_question(db, question_id)
    if not q:
        raise HTTPException(404, "Question not found")
    return q

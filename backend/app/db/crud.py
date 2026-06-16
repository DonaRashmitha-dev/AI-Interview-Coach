from sqlalchemy.orm import Session
from sqlalchemy.sql.expression import func
from app.db.models import QuestionModel, AttemptModel, FeedbackModel, KnowledgeChunkModel
from app.schemas import FeedbackCreate
from typing import Optional, List


def get_questions(db, role=None, category=None, difficulty=None,
                  question_type=None, interview_stage=None, company=None,
                  page=1, page_size=20):
    q = db.query(QuestionModel)
    if role:           q = q.filter(QuestionModel.role == role)
    if category:       q = q.filter(QuestionModel.category == category)
    if difficulty:     q = q.filter(QuestionModel.difficulty == difficulty)
    if question_type:  q = q.filter(QuestionModel.question_type == question_type)
    if interview_stage: q = q.filter(QuestionModel.interview_stage == interview_stage)
    if company:        q = q.filter(QuestionModel.company == company)
    total = q.count()
    items = q.offset((page - 1) * page_size).limit(page_size).all()
    return items, total


def get_question(db, question_id):
    return db.query(QuestionModel).filter(QuestionModel.id == question_id).first()


def get_random_question(db, role=None, company=None):
    q = db.query(QuestionModel)
    if role:    q = q.filter(QuestionModel.role == role)
    if company: q = q.filter(QuestionModel.company == company)
    return q.order_by(func.random()).first()


def get_companies(db):
    rows = (
        db.query(QuestionModel.company)
        .filter(QuestionModel.company.isnot(None))
        .distinct()
        .all()
    )
    return sorted([r[0] for r in rows if r[0]])


def create_attempt(db, question_id, answer_text=None, code=None, language="python"):
    a = AttemptModel(
        question_id=question_id,
        answer_text=answer_text,
        code=code,
        language=language,
    )
    db.add(a)
    db.commit()
    db.refresh(a)
    return a


def save_feedback(db, feedback: FeedbackCreate):
    fb = FeedbackModel(
        attempt_id=feedback.attempt_id,
        correctness_score=feedback.correctness_score,
        interviewer_verdict=feedback.interviewer_verdict.value,
        improvement_suggestions=feedback.improvement_suggestions,
        key_strengths=feedback.key_strengths,
        key_weaknesses=feedback.key_weaknesses,
        better_approach=feedback.better_approach,
        time_complexity=feedback.time_complexity,
        space_complexity=feedback.space_complexity,
        edge_cases_missed=feedback.edge_cases_missed,
        code_quality_score=feedback.code_quality_score,
        structure_score=feedback.structure_score,
        depth_score=feedback.depth_score,
        communication_score=feedback.communication_score,
        star_format_used=feedback.star_format_used,
    )
    db.add(fb)
    db.commit()
    db.refresh(fb)
    return fb


def get_attempts_for_question(db, question_id):
    return db.query(AttemptModel).filter(AttemptModel.question_id == question_id).all()


def get_all_attempts(db, page=1, page_size=20):
    q = db.query(AttemptModel)
    total = q.count()
    items = q.order_by(AttemptModel.created_at.desc()).offset((page - 1) * page_size).limit(page_size).all()
    return items, total


def search_knowledge(db, keywords: List[str], role: Optional[str] = None, limit: int = 5):
    """Simple keyword search for RAG context retrieval."""
    q = db.query(KnowledgeChunkModel)
    if role:
        q = q.filter(KnowledgeChunkModel.role_tags.contains([role]))
    chunks = q.all()
    # Score by keyword overlap
    kw_lower = [k.lower() for k in keywords]
    def score(chunk):
        text = (chunk.topic + " " + chunk.subtopic + " " + chunk.content).lower()
        return sum(1 for k in kw_lower if k in text)
    ranked = sorted(chunks, key=score, reverse=True)
    return [c for c in ranked[:limit] if score(c) > 0]

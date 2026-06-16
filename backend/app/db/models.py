from sqlalchemy import Column, Integer, String, Float, JSON, ForeignKey, DateTime, Boolean, Text
from sqlalchemy.orm import relationship, DeclarativeBase
from datetime import datetime


class Base(DeclarativeBase):
    pass


class QuestionModel(Base):
    __tablename__ = "questions"
    id                        = Column(Integer, primary_key=True, index=True)
    title                     = Column(String, unique=True, index=True)
    role                      = Column(String, index=True)
    company                   = Column(String, nullable=True, index=True)
    question_type             = Column(String, index=True)
    interview_stage           = Column(String)
    difficulty                = Column(String, index=True)
    category                  = Column(String, index=True)
    problem_statement         = Column(Text)
    expected_answer_summary   = Column(Text)
    key_points                = Column(JSON, default=list)
    follow_up_questions       = Column(JSON, default=list)
    evaluation_criteria       = Column(JSON, default=list)
    common_mistakes           = Column(JSON, default=list)
    expected_time_complexity  = Column(String, nullable=True)
    expected_space_complexity = Column(String, nullable=True)
    attempts = relationship("AttemptModel", back_populates="question")


class AttemptModel(Base):
    __tablename__ = "attempts"
    id          = Column(Integer, primary_key=True, index=True)
    question_id = Column(Integer, ForeignKey("questions.id"))
    answer_text = Column(Text, nullable=True)
    code        = Column(Text, nullable=True)
    language    = Column(String, default="python")
    created_at  = Column(DateTime, default=datetime.utcnow)
    question    = relationship("QuestionModel", back_populates="attempts")
    feedback    = relationship("FeedbackModel", back_populates="attempt", uselist=False)


class FeedbackModel(Base):
    __tablename__ = "feedback"
    id                      = Column(Integer, primary_key=True, index=True)
    attempt_id              = Column(Integer, ForeignKey("attempts.id"))
    correctness_score       = Column(Integer)
    interviewer_verdict     = Column(String)
    improvement_suggestions = Column(JSON, default=list)
    key_strengths           = Column(JSON, default=list)
    key_weaknesses          = Column(JSON, default=list)
    better_approach         = Column(Text, nullable=True)
    time_complexity         = Column(String, nullable=True)
    space_complexity        = Column(String, nullable=True)
    edge_cases_missed       = Column(JSON, default=list)
    code_quality_score      = Column(Integer, nullable=True)
    structure_score         = Column(Integer, nullable=True)
    depth_score             = Column(Integer, nullable=True)
    communication_score     = Column(Integer, nullable=True)
    star_format_used        = Column(Boolean, nullable=True)
    attempt = relationship("AttemptModel", back_populates="feedback")


class KnowledgeChunkModel(Base):
    __tablename__ = "knowledge_chunks"
    id        = Column(Integer, primary_key=True, index=True)
    topic     = Column(String, index=True)
    subtopic  = Column(String, index=True)
    role_tags = Column(JSON, default=list)   # ["Product Manager","Consulting",...]
    content   = Column(Text)
    keywords  = Column(JSON, default=list)

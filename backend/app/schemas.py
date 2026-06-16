from __future__ import annotations
from enum import Enum
from typing import List, Optional, Dict, Any
from pydantic import BaseModel


class Role(str, Enum):
    sde              = "Software Engineer"
    product_manager  = "Product Manager"
    data_scientist   = "Data Scientist"
    ml_engineer      = "ML Engineer"
    business_analyst = "Business Analyst"
    finance          = "Finance / Investment Banking"
    consulting       = "Consulting"
    hr               = "HR / People Ops"
    marketing        = "Marketing"
    designer         = "UX / Designer"
    operations       = "Operations / Supply Chain"
    general          = "General / Behavioural"


class QuestionType(str, Enum):
    coding          = "Coding"
    system_design   = "System Design"
    behavioural     = "Behavioural"
    case_study      = "Case Study"
    technical       = "Technical"
    sql             = "SQL"
    statistics      = "Statistics"
    ml_theory       = "ML Theory"
    product_sense   = "Product Sense"
    estimation      = "Estimation / Guesstimate"
    finance_theory  = "Finance Theory"
    hr_situational  = "HR Situational"
    marketing_case  = "Marketing Case"
    design_critique = "Design Critique"
    metrics         = "Metrics"   # FIX: was used in seed data but missing from enum


class InterviewStage(str, Enum):
    screening  = "Screening"
    technical  = "Technical Round"
    managerial = "Managerial Round"
    hr         = "HR Round"
    final      = "Final / Partner Round"


class Difficulty(str, Enum):
    easy   = "Easy"
    medium = "Medium"
    hard   = "Hard"


class Category(str, Enum):
    # SDE
    arrays          = "Arrays"
    strings         = "Strings"
    trees           = "Trees"
    graphs          = "Graphs"
    dp              = "Dynamic Programming"
    system_design   = "System Design"
    os              = "Operating Systems"
    networking      = "Networking"
    databases       = "Databases"
    cs_fundamentals = "CS Fundamentals"
    # PM
    product_sense  = "Product Sense"
    metrics        = "Metrics"
    estimation     = "Estimation"
    product_design = "Product Design"
    strategy       = "Strategy"
    negotiation    = "Negotiation"
    # DS / ML
    statistics  = "Statistics"
    ml_theory   = "Machine Learning"
    sql_category = "SQL"
    ab_testing  = "A/B Testing"
    # Finance
    valuation  = "Valuation"
    accounting = "Accounting"
    markets    = "Markets"
    # Consulting
    case_frameworks = "Case Frameworks"
    market_sizing   = "Market Sizing"
    profitability   = "Profitability"
    unconventional  = "Unconventional / Creative Case"
    # HR / Behavioural
    leadership     = "Leadership"
    conflict       = "Conflict Resolution"
    teamwork       = "Teamwork"
    self_awareness = "Self Awareness"
    # Marketing
    brand    = "Brand Strategy"
    campaign = "Campaign Analysis"
    # Design
    ux_process    = "UX Process"
    visual_design = "Visual Design"
    # Operations
    process      = "Process Improvement"
    supply_chain = "Supply Chain"


class InterviewerVerdict(str, Enum):
    strong_hire = "Strong Hire"
    hire        = "Hire"
    no_hire     = "No Hire"


class Question(BaseModel):
    id: int
    title: str
    role: Role
    company: Optional[str] = None
    question_type: QuestionType
    interview_stage: InterviewStage
    difficulty: Difficulty
    category: Category
    problem_statement: str
    expected_answer_summary: str
    key_points: List[str] = []
    follow_up_questions: List[str] = []
    evaluation_criteria: List[str] = []
    common_mistakes: List[str] = []
    expected_time_complexity: Optional[str] = None
    expected_space_complexity: Optional[str] = None

    class Config:
        from_attributes = True


class QuestionList(BaseModel):
    questions: List[Question]
    total: int
    page: int
    page_size: int


class CodeReviewRequest(BaseModel):
    question_id: int
    code: str
    language: str = "python"


class TextAnswerRequest(BaseModel):
    question_id: int
    answer: str


class FeedbackCreate(BaseModel):
    attempt_id: int
    correctness_score: int
    interviewer_verdict: InterviewerVerdict
    improvement_suggestions: List[str] = []
    key_strengths: List[str] = []
    key_weaknesses: List[str] = []
    better_approach: Optional[str] = None
    time_complexity: Optional[str] = None
    space_complexity: Optional[str] = None
    edge_cases_missed: List[str] = []
    code_quality_score: Optional[int] = None
    structure_score: Optional[int] = None
    depth_score: Optional[int] = None
    communication_score: Optional[int] = None
    star_format_used: Optional[bool] = None


class FeedbackResponse(FeedbackCreate):
    id: int
    class Config:
        from_attributes = True


class AttemptResponse(BaseModel):
    id: int
    question_id: int
    answer_text: Optional[str] = None
    code: Optional[str] = None
    language: Optional[str] = None
    feedback: Optional[FeedbackResponse] = None
    class Config:
        from_attributes = True


class ProgressStats(BaseModel):
    total_attempts: int
    avg_score: float
    questions_attempted: int
    by_role: Dict[str, int]
    by_category: Dict[str, int]
    by_difficulty: Dict[str, int]
    recent_scores: List[float]


class MockStartRequest(BaseModel):
    question_id: int
    duration_minutes: int = 45


class MockAnswerRequest(BaseModel):
    session_id: str
    answer: str


class MockEndRequest(BaseModel):
    session_id: str


class MockSessionResponse(BaseModel):
    session_id: str
    question: Question
    time_remaining: int
    follow_up_question: Optional[str] = None


class MockResultResponse(BaseModel):
    overall_score: float
    final_verdict: str
    key_strengths: List[str]
    key_weaknesses: List[str]
    recommendation: str

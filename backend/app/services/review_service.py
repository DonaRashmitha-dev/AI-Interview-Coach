from __future__ import annotations
import json, logging, re
from pathlib import Path
from typing import Optional
from langchain_core.documents import Document
from langchain_community.embeddings import OllamaEmbeddings
from langchain_community.llms import Ollama
from langchain_community.vectorstores import FAISS
from langchain_core.prompts import PromptTemplate
from app.core.config import settings
from app.schemas import FeedbackCreate, InterviewerVerdict

logger = logging.getLogger(__name__)

_PROMPT = PromptTemplate(
    input_variables=["context","question_title","difficulty","category",
                     "problem_statement","expected_time","expected_space",
                     "common_mistakes","code"],
    template="""You are a senior engineer conducting a technical interview.
CONTEXT: {context}
QUESTION: {question_title} | {difficulty} | {category}
{problem_statement}
Expected Time: {expected_time} | Expected Space: {expected_space}
Common Mistakes: {common_mistakes}
CANDIDATE CODE:
{code}
Respond ONLY with valid JSON no markdown:
{{
  "correctness_score": <1-10>,
  "time_complexity": "<string>",
  "space_complexity": "<string>",
  "edge_cases_missed": ["<string>"],
  "code_quality_score": <1-10>,
  "interviewer_verdict": "<Strong Hire|Hire|No Hire>",
  "improvement_suggestions": ["<string>"],
  "better_approach": "<string or null>"
}}"""
)

class ReviewService:
    _instance: Optional[ReviewService] = None

    def __init__(self):
        self._llm = Ollama(base_url=settings.OLLAMA_BASE_URL, model=settings.OLLAMA_MODEL, temperature=settings.LLM_TEMPERATURE)
        self._embeddings = OllamaEmbeddings(base_url=settings.OLLAMA_BASE_URL, model=settings.EMBED_MODEL)
        self._vectorstore: Optional[FAISS] = None
        self._load_index()

    @classmethod
    def get(cls) -> ReviewService:
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    def _load_index(self):
        p = Path(settings.FAISS_INDEX_PATH)
        if p.exists():
            try:
                self._vectorstore = FAISS.load_local(str(p), self._embeddings, allow_dangerous_deserialization=True)
                return
            except Exception as e:
                logger.warning("FAISS load failed: %s", e)
        self._vectorstore = FAISS.from_documents([Document(page_content="placeholder", metadata={})], self._embeddings)
        self._save_index()

    def _save_index(self):
        if self._vectorstore:
            Path(settings.FAISS_INDEX_PATH).mkdir(parents=True, exist_ok=True)
            self._vectorstore.save_local(settings.FAISS_INDEX_PATH)

    def review(self, question, code: str) -> FeedbackCreate:
        try:
            docs = self._vectorstore.similarity_search(question.problem_statement, k=settings.RAG_TOP_K)
            context = "\n\n".join(d.page_content for d in docs)
        except:
            context = "No context."
        prompt = _PROMPT.format(context=context, question_title=question.title,
                                difficulty=question.difficulty, category=question.category,
                                problem_statement=question.problem_statement,
                                expected_time=question.expected_time_complexity,
                                expected_space=question.expected_space_complexity,
                                common_mistakes=", ".join(question.common_mistakes or []),
                                code=code)
        raw = self._llm.invoke(prompt)
        return self._parse(raw)

    @staticmethod
    def _parse(raw: str) -> FeedbackCreate:
        cleaned = re.sub(r"```(?:json)?|```", "", raw).strip()
        match = re.search(r"\{.*\}", cleaned, re.DOTALL)
        if not match:
            raise ValueError(f"No JSON found: {raw[:300]}")
        data = json.loads(match.group())
        try:
            verdict = InterviewerVerdict(data.get("interviewer_verdict", "No Hire"))
        except ValueError:
            verdict = InterviewerVerdict.no_hire
        return FeedbackCreate(
            attempt_id=0,
            correctness_score=max(1, min(10, int(data.get("correctness_score", 5)))),
            time_complexity=data.get("time_complexity", "Unknown"),
            space_complexity=data.get("space_complexity", "Unknown"),
            edge_cases_missed=data.get("edge_cases_missed", []),
            code_quality_score=max(1, min(10, int(data.get("code_quality_score", 5)))),
            interviewer_verdict=verdict,
            improvement_suggestions=data.get("improvement_suggestions", []),
            better_approach=data.get("better_approach") or None,
        )

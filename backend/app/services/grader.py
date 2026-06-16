"""
AI Grader with RAG knowledge context.
Retrieves relevant knowledge chunks and injects them into the grading prompt.
"""
import os
import httpx
from app.db.session import SessionLocal
from app.db import crud

ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")
MODEL = "claude-sonnet-4-6"


def _get_rag_context(question, answer_text: str = "") -> str:
    """Retrieve relevant knowledge chunks for RAG context."""
    db = SessionLocal()
    try:
        keywords = question.title.lower().split() + (answer_text.lower().split()[:20] if answer_text else [])
        # Filter to meaningful keywords (remove stop words)
        stop = {"the","a","an","is","are","was","were","be","been","being","have","has","had","do","does","did",
                "will","would","could","should","may","might","for","to","of","in","on","at","by","with","how"}
        kw_filtered = [k for k in keywords if k not in stop and len(k) > 3][:15]
        chunks = crud.search_knowledge(db, kw_filtered, role=question.role, limit=3)
        if not chunks:
            return ""
        context = "\n\n---KNOWLEDGE BASE CONTEXT (use to improve your evaluation)---\n"
        for c in chunks:
            context += f"\n## {c.topic}: {c.subtopic}\n{c.content[:800]}\n"
        return context
    finally:
        db.close()


async def grade_text_answer(question, answer_text: str) -> dict:
    """Grade a text/verbal answer (PM, consulting, behavioural, finance, stats)."""
    rag_context = _get_rag_context(question, answer_text)

    system_prompt = f"""You are an expert interviewer and evaluator for {question.role} roles.
You grade candidate answers rigorously but fairly, the way a senior interviewer at a top company would.
{rag_context}

Return ONLY a valid JSON object with this exact schema:
{{
  "correctness_score": <int 0-100>,
  "interviewer_verdict": <"Strong Hire"|"Hire"|"No Hire">,
  "key_strengths": [<string>, ...],
  "key_weaknesses": [<string>, ...],
  "improvement_suggestions": [<string>, ...],
  "better_approach": <string or null>,
  "structure_score": <int 0-10>,
  "depth_score": <int 0-10>,
  "communication_score": <int 0-10>,
  "star_format_used": <true|false|null>
}}"""

    user_prompt = f"""Question: {question.title}

Problem Statement:
{question.problem_statement}

Expected Answer Summary:
{question.expected_answer_summary}

Key Points to Cover:
{chr(10).join(f"- {p}" for p in question.key_points)}

Evaluation Criteria:
{chr(10).join(f"- {c}" for c in question.evaluation_criteria)}

Common Mistakes:
{chr(10).join(f"- {m}" for m in question.common_mistakes)}

Candidate Answer:
{answer_text}

Grade this answer. Be specific about what was good and what was missing."""

    return await _call_claude(system_prompt, user_prompt)


async def grade_code_answer(question, code: str, language: str) -> dict:
    """Grade a coding answer (SDE)."""
    rag_context = _get_rag_context(question)

    system_prompt = f"""You are an expert software engineer and technical interviewer.
Grade the candidate code for correctness, efficiency, code quality, and edge-case handling.
{rag_context}

Return ONLY a valid JSON object:
{{
  "correctness_score": <int 0-100>,
  "interviewer_verdict": <"Strong Hire"|"Hire"|"No Hire">,
  "key_strengths": [<string>, ...],
  "key_weaknesses": [<string>, ...],
  "improvement_suggestions": [<string>, ...],
  "better_approach": <string or null>,
  "time_complexity": <string>,
  "space_complexity": <string>,
  "edge_cases_missed": [<string>, ...],
  "code_quality_score": <int 0-10>
}}"""

    user_prompt = f"""Question: {question.title}

Problem Statement:
{question.problem_statement}

Expected Time Complexity: {question.expected_time_complexity or "Not specified"}
Expected Space Complexity: {question.expected_space_complexity or "Not specified"}

Key Points:
{chr(10).join(f"- {p}" for p in question.key_points)}

Candidate Code ({language}):
```{language}
{code}
```

Grade this solution. Identify the time/space complexity achieved, edge cases missed, and code quality issues."""

    return await _call_claude(system_prompt, user_prompt)


async def _call_claude(system_prompt: str, user_prompt: str) -> dict:
    import json as json_lib
    async with httpx.AsyncClient(timeout=60.0) as client:
        response = await client.post(
            "https://api.anthropic.com/v1/messages",
            headers={
                "x-api-key": ANTHROPIC_API_KEY,
                "anthropic-version": "2023-06-01",
                "content-type": "application/json",
            },
            json={
                "model": MODEL,
                "max_tokens": 1500,
                "system": system_prompt,
                "messages": [{"role": "user", "content": user_prompt}],
            },
        )
        response.raise_for_status()
        data = response.json()
        text = data["content"][0]["text"]
        # Strip markdown fences if present
        text = text.strip()
        if text.startswith("```"):
            text = text.split("```")[1]
            if text.startswith("json"):
                text = text[4:]
        return json_lib.loads(text.strip())

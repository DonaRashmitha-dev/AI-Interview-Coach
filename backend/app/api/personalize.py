import os, re, json
from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from fastapi.responses import JSONResponse
from typing import Optional
import httpx

router = APIRouter()

async def call_groq(api_key: str, messages: list, model: str = "llama-3.3-70b-versatile") -> str:
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": model,
        "messages": messages,
        "temperature": 0.7,
        "max_tokens": 2048,
    }
    async with httpx.AsyncClient(timeout=60.0) as client:
        resp = await client.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers=headers,
            json=payload,
        )
        if resp.status_code != 200:
            raise HTTPException(status_code=resp.status_code, detail=f"Groq error: {resp.text}")
        data = resp.json()
        return data["choices"][0]["message"]["content"]


async def extract_text_from_file(file: UploadFile) -> str:
    content = await file.read()
    filename = file.filename.lower()

    if filename.endswith(".txt"):
        return content.decode("utf-8", errors="ignore")

    if filename.endswith(".pdf"):
        try:
            import pdfplumber
            import io
            with pdfplumber.open(io.BytesIO(content)) as pdf:
                return "\n".join(page.extract_text() or "" for page in pdf.pages)
        except ImportError:
            try:
                import pypdf
                import io
                reader = pypdf.PdfReader(io.BytesIO(content))
                return "\n".join(page.extract_text() or "" for page in reader.pages)
            except ImportError:
                return "[PDF uploaded - install pdfplumber or pypdf to extract text]"

    if filename.endswith(".docx"):
        try:
            import docx
            import io
            doc = docx.Document(io.BytesIO(content))
            return "\n".join(p.text for p in doc.paragraphs)
        except ImportError:
            return "[DOCX uploaded - install python-docx to extract text]"

    return content.decode("utf-8", errors="ignore")


@router.post("/api/v1/personalize")
async def personalize(
    groq_api_key: str = Form(...),
    role: str = Form(...),
    company: Optional[str] = Form(""),
    job_description: Optional[str] = Form(""),
    resume: Optional[UploadFile] = File(None),
):
    if not groq_api_key.strip():
        raise HTTPException(status_code=400, detail="Groq API key is required")
    if not role.strip():
        raise HTTPException(status_code=400, detail="Role is required")

    resume_text = ""
    if resume and resume.filename:
        resume_text = await extract_text_from_file(resume)
        resume_text = resume_text[:3000]

    context_parts = [f"Role/Interview Type: {role.strip()}"]
    if company.strip():
        context_parts.append(f"Company/Organization: {company.strip()}")
    if job_description.strip():
        context_parts.append(f"Job Description:\n{job_description.strip()[:1500]}")
    if resume_text.strip():
        context_parts.append(f"Candidate Resume:\n{resume_text.strip()}")

    context = "\n\n".join(context_parts)

    system_prompt = """You are an expert interview coach who helps candidates prepare for ANY type of interview - 
software engineering, consulting, finance, government jobs (UPSC/SSC/PSC), CA/CFA exams, visa interviews, 
medical college interviews, law school interviews, MBA admissions, and everything else.

You generate highly targeted, realistic interview questions based on the candidate's specific situation.

Always respond with a JSON object in this exact format:
{
  "role_summary": "One sentence describing what this interview is for",
  "questions": [
    {
      "question": "The interview question text",
      "category": "Category (e.g. Technical, Behavioral, Case Study, Situational, Subject Knowledge, etc.)",
      "difficulty": "Easy/Medium/Hard",
      "why_asked": "Brief explanation of why interviewers ask this",
      "tip": "One sentence tip for answering"
    }
  ],
  "preparation_advice": "3-4 sentences of specific advice for this interview type"
}

Generate exactly 12 questions. Make them specific, realistic, and useful.
Do not include any text outside the JSON object."""

    user_prompt = f"""Generate personalized interview questions for this candidate:

{context}

Focus on:
- Questions specific to this exact role/interview type
- Questions that match the candidate's experience level (if resume provided)
- Mix of difficulty levels
- Real questions that are actually asked in this type of interview
- If this is a government/UPSC/visa interview, include relevant domain-specific questions
- If technical role, include technical questions appropriate to the level"""

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt},
    ]

    raw = await call_groq(groq_api_key, messages)

    try:
        clean = re.sub(r"```json|```", "", raw).strip()
        result = json.loads(clean)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", raw, re.DOTALL)
        if match:
            try:
                result = json.loads(match.group())
            except:
                raise HTTPException(status_code=500, detail="Failed to parse AI response")
        else:
            raise HTTPException(status_code=500, detail="AI returned invalid response")

    return JSONResponse(content=result)


@router.post("/api/v1/grade-answer")
async def grade_answer(
    groq_api_key: str = Form(...),
    question: str = Form(...),
    answer: str = Form(...),
    role: str = Form(""),
    category: str = Form(""),
):
    if not groq_api_key.strip():
        raise HTTPException(status_code=400, detail="Groq API key is required")

    system_prompt = """You are an expert interview coach grading candidate answers.
    
Respond with a JSON object in this exact format:
{
  "score": 7,
  "score_label": "Good",
  "strengths": ["strength 1", "strength 2"],
  "improvements": ["improvement 1", "improvement 2"],
  "ideal_answer_outline": "A brief outline of what an ideal answer looks like",
  "follow_up_questions": ["follow up 1", "follow up 2"]
}

Score from 1-10. Score labels: 1-3 Needs Work, 4-6 Developing, 7-8 Good, 9-10 Excellent.
Be constructive and specific. No text outside the JSON."""

    user_prompt = f"""Grade this interview answer:

Role: {role}
Category: {category}
Question: {question}

Candidate's Answer: {answer}"""

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt},
    ]

    raw = await call_groq(groq_api_key, messages)

    try:
        clean = re.sub(r"```json|```", "", raw).strip()
        result = json.loads(clean)
    except:
        match = re.search(r"\{.*\}", raw, re.DOTALL)
        if match:
            try:
                result = json.loads(match.group())
            except:
                raise HTTPException(status_code=500, detail="Failed to parse AI response")
        else:
            raise HTTPException(status_code=500, detail="AI returned invalid response")

    return JSONResponse(content=result)


@router.get("/api/v1/verify-groq-key")
async def verify_groq_key(api_key: str):
    try:
        await call_groq(
            api_key,
            [{"role": "user", "content": "Say OK"}],
        )
        return {"valid": True, "message": "API key is working!"}
    except HTTPException as e:
        if e.status_code == 401:
            return {"valid": False, "message": "Invalid API key"}
        return {"valid": False, "message": str(e.detail)}
    except Exception as e:
        return {"valid": False, "message": str(e)}
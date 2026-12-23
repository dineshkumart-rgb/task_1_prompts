import os
import re
from typing import Optional

from dotenv import load_dotenv
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from pydantic import BaseModel

load_dotenv()

API_KEY = os.getenv("OPENAI_API_KEY") or os.getenv("GEMINI_API_KEY") or ""
MAX_FILE_SIZE_BYTES = 2 * 1024 * 1024  # 2 MB
ALLOWED_EXTENSIONS = {".txt", ".md", ".pdf"}

app = FastAPI(
    title="AI Resume Analyzer API",
    version="1.0.0",
    description="Week 4 Day 5 - Part 3 FastAPI endpoint for resume parsing and JD matching.",
)


class AnalyzeResponse(BaseModel):
    candidate_name: str
    score: int
    matched_skills: list[str]
    missing_skills: list[str]
    reasoning: str
    token_usage: dict
    estimated_cost_usd: float


@app.get("/health")
def health_check():
    return {
        "status": "ok",
        "api_key_configured": bool(API_KEY),
    }


def extract_skills(text: str) -> set[str]:
    known_skills = [
        "python", "sql", "git", "fastapi", "docker", "pandas",
        "power bi", "pytorch", "nlp", "postgresql", "redis", "llm", "rag",
    ]
    lower = text.lower()
    return {skill for skill in known_skills if re.search(rf"\b{re.escape(skill)}\b", lower)}


def guess_candidate_name(text: str) -> str:
    for line in text.splitlines():
        cleaned = line.strip()
        if cleaned and len(cleaned) < 60:
            return cleaned
    return "Unknown Candidate"


@app.post("/analyze", response_model=AnalyzeResponse)
async def analyze_resume(
    job_description: str = Form(..., description="Target job description text"),
    resume_text: Optional[str] = Form(default=None, description="Optional raw resume text"),
    resume_file: Optional[UploadFile] = File(default=None, description="Resume file (.txt, .md, .pdf)"),
):
    if not resume_file and not (resume_text and resume_text.strip()):
        raise HTTPException(status_code=400, detail="Provide either resume_file or resume_text.")

    extracted_text = ""

    if resume_file is not None:
        filename = resume_file.filename or ""
        ext = os.path.splitext(filename)[1].lower()
        if ext not in ALLOWED_EXTENSIONS:
            raise HTTPException(
                status_code=400,
                detail=f"Unsupported file type '{ext}'. Allowed: .txt, .md, .pdf",
            )

        content = await resume_file.read()
        if len(content) == 0:
            raise HTTPException(status_code=400, detail="Uploaded resume file is empty.")
        if len(content) > MAX_FILE_SIZE_BYTES:
            raise HTTPException(
                status_code=413,
                detail="File exceeds max size limit of 2 MB.",
            )

        if ext == ".pdf":
            try:
                import fitz  # PyMuPDF

                doc = fitz.open(stream=content, filetype="pdf")
                extracted_text = "\n".join(page.get_text() for page in doc).strip()
                doc.close()
            except Exception:
                raise HTTPException(
                    status_code=422,
                    detail="Unable to extract text from PDF (possibly scanned or corrupted).",
                )
            if not extracted_text:
                raise HTTPException(
                    status_code=422,
                    detail="No text found in PDF (scanned file).",
                )
        else:
            extracted_text = content.decode("utf-8", errors="ignore").strip()

    if resume_text and resume_text.strip():
        extracted_text = f"{extracted_text}\n{resume_text.strip()}".strip()

    if not extracted_text:
        raise HTTPException(status_code=400, detail="Resume content is empty after parsing.")

    resume_skills = extract_skills(extracted_text)
    jd_skills = extract_skills(job_description)

    if jd_skills:
        matched = sorted(resume_skills & jd_skills)
        missing = sorted(jd_skills - resume_skills)
        score = round((len(matched) / len(jd_skills)) * 100)
    else:
        matched = sorted(resume_skills)
        missing = []
        score = 50

    candidate_name = guess_candidate_name(extracted_text)
    prompt_tokens = max(1, (len(extracted_text) + len(job_description)) // 4)
    completion_tokens = 120
    total_tokens = prompt_tokens + completion_tokens
    estimated_cost = round((prompt_tokens * 0.00000015) + (completion_tokens * 0.0000006), 7)

    return AnalyzeResponse(
        candidate_name=candidate_name,
        score=score,
        matched_skills=matched,
        missing_skills=missing,
        reasoning=f"Matched {len(matched)}/{max(1, len(jd_skills))} required skills from JD.",
        token_usage={
            "prompt_tokens": prompt_tokens,
            "completion_tokens": completion_tokens,
            "total_tokens": total_tokens,
        },
        estimated_cost_usd=estimated_cost,
    )
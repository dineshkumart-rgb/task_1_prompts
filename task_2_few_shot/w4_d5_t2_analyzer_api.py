import asyncio
import json
import logging
import os
import time
import uuid
from typing import List, Optional

from fastapi import FastAPI, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

# Basic logging setup with request ID support
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)
logger = logging.getLogger("resume_analyzer_api")

MAX_RESUME_TOKENS = int(os.getenv("MAX_RESUME_TOKENS", "3000"))
LLM_TIMEOUT_SECONDS = float(os.getenv("LLM_TIMEOUT_SECONDS", "15.0"))
MAX_RETRIES = int(os.getenv("LLM_MAX_RETRIES", "2"))
BATCH_CONCURRENCY = int(os.getenv("BATCH_CONCURRENCY", "3"))

app = FastAPI(title="AI Resume Analyzer - Error Handling & Timeouts")


class AnalyzeResponse(BaseModel):
    request_id: str
    candidate_name: str
    score: int = Field(ge=0, le=100)
    matched_skills: List[str]
    missing_skills: List[str]
    reasoning: str
    token_usage: dict
    estimated_cost_usd: float


class BatchItem(BaseModel):
    resume_text: str
    job_description: str


class BatchAnalyzeRequest(BaseModel):
    items: List[BatchItem]


def estimate_tokens(text: str) -> int:
    # Rough approximation (~4 chars per token)
    return max(1, len(text) // 4)


@app.middleware("http")
async def add_request_id_and_logging(request: Request, call_next):
    request_id = request.headers.get("X-Request-ID") or str(uuid.uuid4())[:8]
    request.state.request_id = request_id
    start = time.perf_counter()
    logger.info(f"[{request_id}] START {request.method} {request.url.path}")
    try:
        response = await call_next(request)
    except Exception as exc:
        duration_ms = (time.perf_counter() - start) * 1000
        logger.exception(f"[{request_id}] UNHANDLED ERROR in {duration_ms:.1f}ms: {exc}")
        return JSONResponse(
            status_code=500,
            content={
                "request_id": request_id,
                "error": "Unexpected internal server error. Please try again.",
            },
        )
    duration_ms = (time.perf_counter() - start) * 1000
    response.headers["X-Request-ID"] = request_id
    logger.info(
        f"[{request_id}] END {request.method} {request.url.path} -> "
        f"{response.status_code} ({duration_ms:.1f}ms)"
    )
    return response


class RetryableLLMError(Exception):
    def __init__(self, kind: str, status_code: int, message: str):
        super().__init__(message)
        self.kind = kind
        self.status_code = status_code
        self.message = message


async def _raw_llm_analyze_call(
    resume_text: str, job_description: str, request_id: str
) -> str:
    """
    Simulated LLM call for testing all failure cases cleanly.
    Replace with your real LLM SDK call when deploying to production.
    """
    await asyncio.sleep(0.05)

    if "[SIMULATE_TIMEOUT]" in resume_text:
        await asyncio.sleep(LLM_TIMEOUT_SECONDS + 2)

    if "[SIMULATE_RATE_LIMIT]" in resume_text:
        raise RetryableLLMError(
            kind="rate_limit",
            status_code=503,
            message="LLM provider is rate-limiting requests right now. Please retry shortly.",
        )

    if "[SIMULATE_INVALID_JSON]" in resume_text:
        return "NOT_VALID_JSON {{{ broken"

    jd_skills = {"python", "sql", "git", "fastapi", "docker"}
    resume_lower = resume_text.lower()
    matched = sorted([s for s in jd_skills if s in resume_lower])
    missing = sorted([s for s in jd_skills if s not in resume_lower])
    score = int((len(matched) / len(jd_skills)) * 100)

    first_line = resume_text.strip().splitlines()[0] if resume_text.strip() else "Unknown Candidate"
    candidate_name = first_line[:40] if len(first_line) < 40 else "Unknown Candidate"

    payload = {
        "candidate_name": candidate_name,
        "score": score,
        "matched_skills": matched,
        "missing_skills": missing,
        "reasoning": f"Matched {len(matched)}/{len(jd_skills)} required skills for req {request_id}.",
        "token_usage": {
            "prompt_tokens": estimate_tokens(resume_text + job_description),
            "completion_tokens": 120,
        },
        "estimated_cost_usd": 0.0004,
    }
    return json.dumps(payload)


async def analyze_with_retry(
    resume_text: str, job_description: str, request_id: str
) -> dict:
    last_error: Optional[RetryableLLMError] = None

    for attempt in range(MAX_RETRIES + 1):
        try:
            raw_output = await asyncio.wait_for(
                _raw_llm_analyze_call(resume_text, job_description, request_id),
                timeout=LLM_TIMEOUT_SECONDS,
            )
            return json.loads(raw_output)

        except asyncio.TimeoutError:
            last_error = RetryableLLMError(
                kind="timeout",
                status_code=503,
                message="The AI model took too long to respond. Please try again.",
            )
            logger.warning(f"[{request_id}] Attempt {attempt + 1} timed out.")

        except json.JSONDecodeError:
            last_error = RetryableLLMError(
                kind="invalid_json",
                status_code=502,
                message="Received an invalid response format from the AI service.",
            )
            logger.warning(f"[{request_id}] Attempt {attempt + 1} returned invalid JSON.")

        except RetryableLLMError as exc:
            last_error = exc
            logger.warning(f"[{request_id}] Attempt {attempt + 1} failed ({exc.kind}).")

        if attempt < MAX_RETRIES:
            backoff = 0.5 * (2 ** attempt)
            await asyncio.sleep(backoff)

    raise HTTPException(
        status_code=last_error.status_code if last_error else 502,
        detail={
            "request_id": request_id,
            "error": last_error.message if last_error else "AI service unavailable.",
        },
    )


@app.get("/health")
async def health():
    return {
        "status": "ok",
        "max_resume_tokens": MAX_RESUME_TOKENS,
        "llm_timeout_seconds": LLM_TIMEOUT_SECONDS,
        "batch_concurrency": BATCH_CONCURRENCY,
    }


@app.post("/analyze", response_model=AnalyzeResponse)
async def analyze_resume(
    request: Request,
    job_description: str = Form(...),
    resume_text: Optional[str] = Form(default=None),
    resume_file: Optional[UploadFile] = File(default=None),
):
    request_id = request.state.request_id

    content = (resume_text or "").strip()
    if resume_file is not None and resume_file.filename:
        raw_bytes = await resume_file.read()
        content = raw_bytes.decode("utf-8", errors="replace").strip()

    if not content or not job_description.strip():
        raise HTTPException(
            status_code=422,
            detail={
                "request_id": request_id,
                "error": "Both job_description and resume content are required.",
            },
        )

    token_count = estimate_tokens(content)
    if token_count > MAX_RESUME_TOKENS:
        logger.warning(
            f"[{request_id}] Rejected resume: {token_count} tokens > {MAX_RESUME_TOKENS}."
        )
        raise HTTPException(
            status_code=413,
            detail={
                "request_id": request_id,
                "error": f"Resume exceeds maximum limit of {MAX_RESUME_TOKENS} tokens.",
            },
        )

    result = await analyze_with_retry(content, job_description, request_id)
    return AnalyzeResponse(request_id=request_id, **result)


@app.post("/analyze-batch")
async def analyze_batch(request: Request, payload: BatchAnalyzeRequest):
    request_id = request.state.request_id
    semaphore = asyncio.Semaphore(BATCH_CONCURRENCY)

    async def process_one(index: int, item: BatchItem):
        async with semaphore:
            item_req_id = f"{request_id}-{index}"
            tokens = estimate_tokens(item.resume_text)
            if tokens > MAX_RESUME_TOKENS:
                return {
                    "index": index,
                    "status": 413,
                    "error": f"Resume exceeds {MAX_RESUME_TOKENS} tokens.",
                }
            try:
                data = await analyze_with_retry(
                    item.resume_text, item.job_description, item_req_id
                )
                return {"index": index, "status": 200, "data": data}
            except HTTPException as exc:
                return {"index": index, "status": exc.status_code, "error": exc.detail}

    results = await asyncio.gather(
        *(process_one(i, item) for i, item in enumerate(payload.items))
    )
    return {"request_id": request_id, "results": results}
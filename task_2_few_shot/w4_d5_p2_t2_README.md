# Week 4 Day 5 (2nd Half) - Task 2: AI Resume Analyzer README & Demo
Submitted by: Dinesh Kumar

FastAPI service that compares a candidate resume against a job description, extracts matched and missing skills, returns a match score with reasoning, and handles API errors cleanly.

## Architecture

- Client / Demo Layer: Swagger UI (`/docs`), `curl`, or a 5-minute live demo.
- API Layer (FastAPI): `w4_d5_t2_analyzer_api.py` handles validation, token limits, file uploads, and status codes (`413`, `422`, `502`, `503`).
- Prompt & Retry Layer: Few-shot prompting, JSON parsing, and bounded retries for transient failures.
- Evaluation Layer: `test_w4_d5_p2_t1_eval.py` and `w4_d5_p2_t1_evaluation_report.md` cover mocked LLM tests, golden-set metrics, 2-run score difference, and `pytest-cov`.

## Setup

```bash
git clone <your-repo-url>
cd task_1_prompts/task_2_few_shot
python -m pip install fastapi uvicorn pytest pytest-cov python-multipart
copy w4_d5_p2_t2_.env.example .env

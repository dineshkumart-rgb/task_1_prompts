import json
from pydantic import BaseModel, Field, ValidationError

class ResumeData(BaseModel):
    candidate_name: str
    skills: list[str] = Field(min_length=1)
    years_of_experience: int = Field(ge=0, le=50)

def mock_llm_output(case: str, attempt: int, last_error: str | None) -> str:
    if case == "messy":
        if attempt == 1:
            return json.dumps({"candidate_name": "Arun", "skills": ["Python"], "years_of_experience": 99})
        return json.dumps({"candidate_name": "Arun", "skills": ["Python", "SQL"], "years_of_experience": 5})
    # empty resume: 3 attempts fail
    return json.dumps({"candidate_name": "", "skills": [], "years_of_experience": -1})

def run_with_retry(case: str, max_retries: int = 3) -> dict:
    logs = []
    last_error = None
    for attempt in range(1, max_retries + 1):
        raw = mock_llm_output(case, attempt, last_error)
        tokens = {"prompt_tokens": 120 + attempt * 20, "completion_tokens": 60}
        try:
            data = ResumeData.model_validate_json(raw)
            logs.append({"attempt": attempt, "status": "success", "tokens": tokens})
            return {"case": case, "success": True, "data": data.model_dump(), "logs": logs}
        except ValidationError as e:
            last_error = str(e)
            logs.append({"attempt": attempt, "status": "validation_error", "error": last_error, "tokens": tokens})
    return {"case": case, "success": False, "error": "Max retries (3) exceeded", "last_error": last_error, "logs": logs}

results = {
    "messy_resume": run_with_retry("messy"),
    "empty_resume": run_with_retry("empty"),
}

with open("w4_d4_task1_validation_result.json", "w", encoding="utf-8") as f:
    json.dump(results, f, indent=2, ensure_ascii=False)

for key, res in results.items():
    print(f"=== {key} ===")
    for log in res["logs"]:
        print(f"Attempt {log['attempt']}: {log['status']}")
print("Saved: w4_d4_task1_validation_result.json")
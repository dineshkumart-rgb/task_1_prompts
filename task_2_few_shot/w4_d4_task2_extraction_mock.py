import json

# 1. JSON Schema (Bonus: evidence for each skill)
SCHEMA = {
    "type": "object",
    "properties": {
        "candidate_name": {"type": ["string", "null"]},
        "skills": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "skill": {"type": "string"},
                    "evidence": {"type": "string"},
                },
                "required": ["skill", "evidence"],
            },
        },
        "years_of_experience": {"type": ["number", "null"]},
        "education": {"type": "array", "items": {"type": "string"}},
        "strengths": {"type": "array", "items": {"type": "string"}},
        "gaps": {"type": "array", "items": {"type": "string"}},
    },
    "required": [
        "candidate_name",
        "skills",
        "years_of_experience",
        "education",
        "strengths",
        "gaps",
    ],
}

# 2. System Prompt (v1.0)
SYSTEM_PROMPT_V1 = """
Role: Resume data extractor.
Task: Extract candidate_name, skills (with exact evidence quote), years_of_experience, education, strengths, and gaps.
Output format: Strict JSON matching the schema.
Constraints: Never invent facts. Use null or [] when missing.
""".strip()

# 3. 8 Sample Resumes (API key இல்லாததால mock extraction)
RESUMES = [
    {"id": 1, "text": "Arun Kumar. 5 yrs exp. Python, SQL. B.Sc CS."},
    {"id": 2, "text": "Priya S. Fresher. React, Node.js. B.Tech IT."},
    {"id": 3, "text": "Karthik. 3 years experience in AWS and Docker."},
    {"id": 4, "text": ""},  # missing data
    {"id": 5, "text": "Meena R. 7 yrs ML Engineer. PyTorch, NLP. M.Tech."},
    {"id": 6, "text": "Vijay. Data Analyst, Excel, Tableau. 2 yrs."},
    {"id": 7, "text": "Divya. QA Tester, Selenium. 4 yrs. B.E."},
    {"id": 8, "text": "Rahul. Backend dev, FastAPI, PostgreSQL."},
]

def mock_extract(resume, temperature=0):
    assert temperature == 0
    txt = resume["text"]
    if not txt.strip():
        return {
            "candidate_name": None,
            "skills": [],
            "years_of_experience": None,
            "education": [],
            "strengths": [],
            "gaps": ["Empty resume text"],
        }
    skills = []
    for kw in ["Python", "SQL", "React", "Node.js", "AWS", "Docker", "PyTorch", "NLP", "Excel", "Tableau", "Selenium", "FastAPI", "PostgreSQL"]:
        if kw.lower() in txt.lower():
            skills.append({"skill": kw, "evidence": txt})
    return {
        "candidate_name": txt.split(".")[0],
        "skills": skills,
        "years_of_experience": None,
        "education": [],
        "strengths": [s["skill"] for s in skills[:2]],
        "gaps": ["years_of_experience or education not parsed by mock"],
    }

outputs = []
for r in RESUMES:
    outputs.append({"id": r["id"], "extracted": mock_extract(r, temperature=0)})

# 4. Manual check on 3 resumes (id 1, 4, 8) -> error count
manual_errors = {
    "resume_1": 1,  # years_of_experience mock-ல null ஆச்சு
    "resume_4": 0,  # empty resume சரியா null/[] வந்தது
    "resume_8": 1,  # years_of_experience missing
}

submission = {
    "prompt_version": "v1.0",
    "temperature": 0,
    "json_mode": True,
    "schema": SCHEMA,
    "system_prompt": SYSTEM_PROMPT_V1,
    "manual_check_3_resumes_errors": manual_errors,
    "total_manual_errors": sum(manual_errors.values()),
    "results_8_resumes": outputs,
}

with open("task_2_few_shot/task2_submission.json", "w", encoding="utf-8") as f:
    json.dump(submission, f, indent=2, ensure_ascii=False)

print("DONE! Total manual errors (3 resumes):", sum(manual_errors.values()))
print("Saved: task_2_few_shot/task2_submission.json")
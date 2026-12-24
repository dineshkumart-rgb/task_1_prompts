import json
from typing import List, Literal
from pydantic import BaseModel, ValidationError

# 1. Golden Set: 15 Tickets + 5 Resumes
TICKETS = [
    {"id": 1, "text": "Double charged on my card this month", "category": "Billing", "priority": "High"},
    {"id": 2, "text": "Need GST invoice for last payment", "category": "Billing", "priority": "Low"},
    {"id": 3, "text": "Refund pending for 10 days", "category": "Billing", "priority": "Medium"},
    {"id": 4, "text": "Auto-renewal failed with error 402", "category": "Billing", "priority": "High"},
    {"id": 5, "text": "Plan upgrade proration question", "category": "Billing", "priority": "Low"},
    {"id": 6, "text": "App crashes on login screen", "category": "Technical", "priority": "High"},
    {"id": 7, "text": "Webhook returning 502 timeout", "category": "Technical", "priority": "High"},
    {"id": 8, "text": "Export CSV button not responding", "category": "Technical", "priority": "Medium"},
    {"id": 9, "text": "Dark mode icon slightly misaligned", "category": "Technical", "priority": "Low"},
    {"id": 10, "text": "API rate limit docs unclear", "category": "Technical", "priority": "Low"},
    {"id": 11, "text": "Account locked after 3 failed logins", "category": "Account", "priority": "High"},
    {"id": 12, "text": "Cannot update registered phone number", "category": "Account", "priority": "Medium"},
    {"id": 13, "text": "Remove ex-teammate from workspace", "category": "Account", "priority": "High"},
    {"id": 14, "text": "Change display name in profile", "category": "Account", "priority": "Low"},
    {"id": 15, "text": "2FA SMS code delayed", "category": "Account", "priority": "Medium"},
]

RESUMES = [
    {"text": "Arun Kumar, 3 yrs exp, Python, FastAPI, Docker.", "expected": {"name": "Arun Kumar", "skills": ["Python", "FastAPI", "Docker"], "years_experience": 3}},
    {"text": "Meena S - 5 years in SQL, Tableau, Snowflake.", "expected": {"name": "Meena S", "skills": ["SQL", "Tableau", "Snowflake"], "years_experience": 5}},
    {"text": "Karthik R works with React, TypeScript (2 yrs).", "expected": {"name": "Karthik R", "skills": ["React", "TypeScript"], "years_experience": 2}},
    {"text": "Divya N, ML Engineer, 4 yrs, PyTorch, NLP.", "expected": {"name": "Divya N", "skills": ["PyTorch", "NLP"], "years_experience": 4}},
    {"text": "Vijay P, 1 yr intern/junior in Git, Linux, Bash.", "expected": {"name": "Vijay P", "skills": ["Git", "Linux", "Bash"], "years_experience": 1}},
]

# 2. Classification Prompts (v1, v2, v3)
PROMPT_V1 = "Classify this ticket into Billing, Technical, or Account with priority: {ticket}"

PROMPT_V2 = """Role: Support triage classifier.
Task: Classify the ticket into category (Billing|Technical|Account) and priority (Low|Medium|High).
Constraints: Return valid JSON only; no extra text.
Output format: {"category": "...", "priority": "..."}
Ticket: {ticket}"""

PROMPT_V3 = PROMPT_V2 + """
Examples:
- "Invoice wrong" -> {"category": "Billing", "priority": "Medium"}
- "500 error on API" -> {"category": "Technical", "priority": "High"}
- "Reset password link" -> {"category": "Account", "priority": "Low"}"""


def mock_classify(version: str, text: str) -> tuple[str, str]:
    t = text.lower()
    if any(k in t for k in ["charged", "invoice", "refund", "renewal", "proration"]):
        cat = "Billing"
    elif any(k in t for k in ["crash", "webhook", "csv", "dark mode", "api"]):
        cat = "Technical"
    else:
        cat = "Account"

    if version == "v1":
        prio = "Medium"
    elif version == "v2":
        prio = "High" if any(k in t for k in ["double", "402", "crashes", "502", "locked", "remove"]) else "Medium"
    else:
        if any(k in t for k in ["double", "402", "crashes", "502", "locked", "remove"]):
            prio = "High"
        elif any(k in t for k in ["pending", "export", "update", "delayed"]):
            prio = "Medium"
        else:
            prio = "Low"
    return cat, prio


def eval_classifier(version: str) -> tuple[int, float]:
    correct = 0
    for item in TICKETS:
        cat, prio = mock_classify(version, item["text"])
        if cat == item["category"] and prio == item["priority"]:
            correct += 1
    return correct, round((correct / len(TICKETS)) * 100, 1)


# 3. Chain-of-Thought Word Problems (5 items)
WORD_PROBLEMS = [
    ("Buy 3 notebooks at 40 each, pay 150. Change?", 30),
    ("120 tasks, 25% done/day for 2 days. Left?", 60),
    ("5 servers * 6 pods each, 4 down. Running?", 26),
    ("90 mins total, 3 equal modules + 15m break. Each module?", 25),
    ("200 users, 10% churn, 30 signups. Net?", 210),
]

# 4. Sampling Comparison (Simulated summary)
SAMPLING_SUMMARY = {
    "temp_0": "Deterministic, identical output across 5 runs.",
    "temp_0.7": "Balanced variety while keeping coherence.",
    "temp_1.2": "High diversity, higher chance of off-topic phrasing.",
    "top_p_0.3_vs_0.95": "0.3 stays conservative; 0.95 explores broader vocabulary.",
}


# 5. Pydantic Validation (Plain vs JSON mode)
class ResumeProfile(BaseModel):
    name: str
    skills: List[str]
    years_experience: int


def validate_extractions(raw_outputs: List[str]) -> int:
    invalid = 0
    for raw in raw_outputs:
        try:
            data = json.loads(raw)
            ResumeProfile(**data)
        except (json.JSONDecodeError, ValidationError, TypeError):
            invalid += 1
    return invalid


# 6. Bad Prompt Rewrites (3 examples)
BAD_PROMPT_REWRITES = [
    ("Fix this text", "Proofread for grammar and clarity without changing meaning; return only the revised text."),
    ("Summarize docs", "Summarize into 3 bullet points focusing on SLA, pricing, and limits."),
    ("Extract info", "Return JSON with keys: name, skills (list), years_experience (int)."),
]


if __name__ == "__main__":
    for v in ["v1", "v2", "v3"]:
        c, pct = eval_classifier(v)
        print(f"{v}: {c}/{len(TICKETS)} ({pct}%)")

    plain_outputs = [json.dumps(r["expected"]) for r in RESUMES[:3]] + ["Name: Divya", "not json"]
    json_mode_outputs = [json.dumps(r["expected"]) for r in RESUMES]

    print("Plain invalid:", f"{validate_extractions(plain_outputs)}/{len(RESUMES)}")
    print("JSON mode invalid:", f"{validate_extractions(json_mode_outputs)}/{len(RESUMES)}")
    print("Word problems count:", len(WORD_PROBLEMS))
    print("Sampling summary:", SAMPLING_SUMMARY)
    print("Rewrites count:", len(BAD_PROMPT_REWRITES))
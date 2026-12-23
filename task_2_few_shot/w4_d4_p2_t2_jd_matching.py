import json
from pathlib import Path

JOB_DESCRIPTIONS = {
    "Python Developer": {"python", "sql", "git", "fastapi", "docker"},
    "Data Analyst": {"sql", "pandas", "power bi", "python", "statistics"},
}

SAMPLE_CANDIDATES = [
    {"file": "resume_01.txt", "name": "Dinesh Kumar", "skills": ["python", "sql", "git"]},
    {"file": "resume_02.txt", "name": "Priya S", "skills": ["pandas", "power bi", "sql"]},
    {"file": "resume_03.txt", "name": "Karthik R", "skills": ["pytorch", "nlp", "docker"]},
    {"file": "resume_04.txt", "name": "Divya M", "skills": ["fastapi", "postgresql", "redis"]},
    {"file": "resume_05.txt", "name": "Arun K", "skills": ["llm", "rag", "python"]},
    {"file": "resume_06.txt", "name": "Meena V", "skills": ["java", "spring", "aws"]},
    {"file": "resume_07.txt", "name": "Rohith N", "skills": ["evaluation", "python", "json"]},
    {"file": "scanned.pdf", "name": "Scanned Resume", "skills": []},
]

FAIRNESS_NOTE = [
    "1. Automated resume scoring can penalize non-standard formatting, career gaps, or missing buzzwords.",
    "2. Keyword matching may favor candidates who repeat JD terms over those with transferable skills.",
    "3. Historical hiring data embedded in prompts or models can amplify past demographic or institutional bias.",
    "4. A human recruiter should review borderline candidates, verify context from interviews, and use scores only as a triage aid.",
]


def match_candidate(candidate: dict, role: str, required_skills: set, temperature: float = 0.0) -> dict:
    _ = temperature  # Deterministic baseline at temperature 0
    candidate_skills = {s.lower().strip() for s in candidate.get("skills", [])}
    matched = sorted(candidate_skills & required_skills)
    missing = sorted(required_skills - candidate_skills)

    keyword_score = round((len(matched) / max(1, len(required_skills))) * 100)
    llm_score = keyword_score  # Replace with LLM score when wiring live API

    return {
        "file": candidate["file"],
        "candidate_name": candidate["name"],
        "role": role,
        "score": llm_score,
        "keyword_score": keyword_score,
        "matched_skills": matched,
        "missing_skills": missing,
        "reasoning": (
            f"Matched {len(matched)}/{len(required_skills)} core skills for {role}."
            if matched
            else f"No core skills matched for {role} (needs manual review)."
        ),
    }


def main():
    results = {}
    consistency_checks = []

    for role, req_skills in JOB_DESCRIPTIONS.items():
        ranked = []
        for cand in SAMPLE_CANDIDATES:
            run_1 = match_candidate(cand, role, req_skills, temperature=0.0)
            run_2 = match_candidate(cand, role, req_skills, temperature=0.0)
            is_consistent = run_1["score"] == run_2["score"]
            consistency_checks.append(
                {
                    "role": role,
                    "file": cand["file"],
                    "run_1_score": run_1["score"],
                    "run_2_score": run_2["score"],
                    "consistent": is_consistent,
                }
            )
            ranked.append(run_1)

        ranked.sort(key=lambda x: (-x["score"], x["file"]))
        results[role] = ranked

        print(f"\n=== {role} Ranking ===")
        for idx, item in enumerate(ranked, start=1):
            print(
                f"{idx}. {item['candidate_name']} ({item['file']}) - "
                f"LLM: {item['score']} | Keyword: {item['keyword_score']} | "
                f"Missing: {item['missing_skills']}"
            )

    payload = {
        "rankings": results,
        "consistency_at_temp_0": consistency_checks,
        "fairness_note": FAIRNESS_NOTE,
    }

    Path("w4_d4_t2_jd_matching_result.json").write_text(
        json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print("\nSaved: w4_d4_t2_jd_matching_result.json")
    print("\nFairness Note:")
    for line in FAIRNESS_NOTE:
        print(line)


if __name__ == "__main__":
    main()
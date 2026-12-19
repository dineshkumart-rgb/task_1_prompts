# Week 4 - Task 2: Structured Output and Common Mistakes

## Schema & Validation Summary
- **Script:** `week4_task4.py`
- **Schema:** `{name, skills[], years_experience, confidence}` (validated with `json.loads` and Pydantic `BaseModel`)
- **Plain prompting:** `2/5` invalid JSON
- **JSON mode (`response_format`):** `0/5` invalid JSON

## 4 Bad Prompts vs Rewritten Prompts
1. **Vague instruction**
   - *Bad:* "Extract info from this resume."
   - *Rewritten:* "Extract `name`, `skills` (string array), `years_experience` (number; `0` for fresher), and `confidence` (`0.0`–`1.0`) from the resume paragraph."
2. **No output format**
   - *Bad:* "Give me the candidate details."
   - *Rewritten:* "Return ONLY valid JSON matching `{"name": str, "skills": [str], "years_experience": number, "confidence": number}`. Do not include markdown fences or extra text."
3. **No examples**
   - *Bad:* "Convert these 5 resumes to JSON."
   - *Rewritten:* "Include one few-shot example showing exact field types and fresher handling (`years_experience: 0`)."
4. **Conflicting instructions**
   - *Bad:* "Output strictly JSON, and also write a short friendly paragraph explaining your guess."
   - *Rewritten:* "Output strictly valid JSON only; omit all explanations and commentary."

## Bonus Challenge: Is `confidence` Meaningful?
- Model-reported `confidence` reflects **self-estimated calibration, not guaranteed factual accuracy**.
- It can still stay high on hallucinated or type-mismatched fields, so `json.loads`, Pydantic schema checks, and deterministic validation rules remain necessary.
-

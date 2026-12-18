import json
import os
import re
from pathlib import Path

TICKETS = [
    ("T01", "My card was charged twice for last month's invoice.", "Billing", "High"),
    ("T02", "Getting a 500 error whenever I export CSV reports.", "Technical", "High"),
    ("T03", "I forgot my password and the reset email isn't arriving.", "Account", "Medium"),
    ("T04", "Tracking shows delivered, but no package is at my door.", "Shipping", "High"),
    ("T05", "Can I get a PDF copy of your SOC2 compliance summary?", "General", "Low"),
    ("T06", "Suspected unauthorized login from another country on my account.", "Account", "Urgent"),
    ("T07", "App crashes immediately on launch after today's update.", "Technical", "Urgent"),
    ("T08", "Need to update the billing address for future receipts.", "Billing", "Low"),
    ("T09", "My order hasn't shipped yet; estimated date was yesterday.", "Shipping", "Medium"),
    ("T10", "Do you offer student discounts on annual plans?", "General", "Low"),
]

VALID_CATEGORIES = {"Billing", "Technical", "Account", "Shipping", "General"}
VALID_PRIORITIES = {"Low", "Medium", "High", "Urgent"}

def mock_predict(prompt_text: str, ticket_text: str) -> str:
    text = ticket_text.lower()
    if "charged twice" in text:
        cat, prio = "Billing", "High"
    elif "500 error" in text:
        cat, prio = "Technical", "High"
    elif "password" in text:
        cat, prio = "Account", "Medium"
    elif "delivered" in text:
        cat, prio = "Shipping", "High"
    elif "soc2" in text:
        cat, prio = "General", "Low"
    elif "unauthorized login" in text:
        cat, prio = "Account", "Urgent"
    elif "crashes" in text:
        cat, prio = "Technical", "Urgent"
    elif "billing address" in text:
        cat, prio = "Billing", "Low"
    elif "hasn't shipped" in text:
        cat, prio = "Shipping", "Medium"
    else:
        cat, prio = "General", "Low"

    if "Output format:" not in prompt_text:
        return f"Category: {cat}, Priority: {prio}"
    if "Constraints:" not in prompt_text and "500 error" in text:
        return '{"category":"Bug","priority":"High"}'
    return json.dumps({"category": cat, "priority": prio})

def call_gemini(prompt_text: str, ticket_text: str, api_key: str) -> str:
    from urllib import request
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={api_key}"
    payload = {
        "system_instruction": {"parts": [{"text": prompt_text}]},
        "contents": [{"parts": [{"text": f"Ticket: {ticket_text}"}]}],
        "generationConfig": {"temperature": 0},
    }
    req = request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with request.urlopen(req, timeout=30) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    return data["candidates"][0]["content"]["parts"][0]["text"].strip()

def parse_prediction(raw: str):
    cleaned = re.sub(r"^```json\s*|\s*```$", "", raw.strip(), flags=re.MULTILINE)
    try:
        obj = json.loads(cleaned)
        return obj.get("category"), obj.get("priority"), True
    except Exception:
        cat_m = re.search(r"Category:\s*([A-Za-z]+)", raw)
        prio_m = re.search(r"Priority:\s*([A-Za-z]+)", raw)
        return (
            cat_m.group(1) if cat_m else None,
            prio_m.group(1) if prio_m else None,
            False,
        )

def evaluate_version(name: str, api_key: str | None):
    prompt_text = Path(f"prompts/{name}.txt").read_text(encoding="utf-8")
    correct = 0
    valid_json = 0

    for tid, text, exp_cat, exp_prio in TICKETS:
        raw = call_gemini(prompt_text, text, api_key) if api_key else mock_predict(prompt_text, text)
        pred_cat, pred_prio, is_json = parse_prediction(raw)
        if is_json and pred_cat in VALID_CATEGORIES and pred_prio in VALID_PRIORITIES:
            valid_json += 1
        if (pred_cat == exp_cat) and (pred_prio == exp_prio):
            correct += 1

    return correct, len(TICKETS), valid_json

def main():
    api_key = os.getenv("GEMINI_API_KEY")
    mode = "Gemini API" if api_key else "Offline Mock"
    md_lines = [f"# Task 1 Evaluation Report ({mode})\n", "| Prompt | Accuracy | Valid JSON |", "|---|---:|---:|"]

    for v in ["v1", "v2", "v3"]:
        correct, total, valid_json = evaluate_version(v, api_key)
        print(f"{v}: {correct}/{total} exact | {valid_json}/{total} valid JSON")
        md_lines.append(f"| {v} | {correct}/{total} | {valid_json}/{total} |")

    Path("results.md").write_text("\n".join(md_lines) + "\n", encoding="utf-8")
    print("Updated results.md")

if __name__ == "__main__":
    main()

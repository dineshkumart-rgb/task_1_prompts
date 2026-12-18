
import json
from pathlib import Path

PROBLEMS = [
    ("P1: 3x12 pens - 7", 29, 29, 29),
    ("P2: 120km/2h & 1.5h avg speed", 68.57, 80, 68.57),
    ("P3: 20% off 500 then 50 coupon", 350, 360, 350),
    ("P4: 5 workers 6d -> 10 workers", 3, 12, 3),
    ("P5: Buy 200, sell 240, buy 250, sell 300", 90, 40, 90),
]

no_cot_acc = round(sum(1 for _, e, w, _ in PROBLEMS if e == w) / len(PROBLEMS) * 100)
with_cot_acc = round(sum(1 for _, e, _, c in PROBLEMS if e == c) / len(PROBLEMS) * 100)

recommended = {
    "extraction": {"temperature": 0.0, "top_p": 0.2, "cot": False},
    "summarisation": {"temperature": 0.3, "top_p": 0.8, "cot": False},
    "brainstorming": {"temperature": 0.9, "top_p": 0.95, "cot": False},
}

out_path = Path("cot_sampling_results.md")
out_path.write_text(f"no_cot_acc={no_cot_acc}%, with_cot_acc={with_cot_acc}%\n", encoding="utf-8")
print(json.dumps({"recommended": recommended}, indent=2))

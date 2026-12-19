# Task 3: Chain-of-Thought and Sampling Results

## 1. Word Problems (Without vs With CoT)
| Problem | Expected | Without CoT | With "Think step by step" |
| --- | --- | --- | --- |
| P1: 3x12 pens - 7 | 29 | 29 | 29 |
| P2: 120km out (2h), back (1.5h) avg speed | 68.57 km/h | 80 km/h | 68.57 km/h |
| P3: 20% off 500, then 50 coupon | 350 | 360 | 350 |
| P4: 5 workers 6 days -> 10 workers | 3 days | 12 days | 3 days |
| P5: Buy 200, sell 240, buy 250, sell 300 | +90 | +40 | +90 |
| Accuracy | - | 20% | 100% |

## 2. Temperature (5 runs each, creative prompt)
- 0.0: Almost same answer every time (very low variation).
- 0.7: Fresh wording, same core idea (moderate variation).
- 1.2: Very different angles, occasional off-tone lines (high variation).

## 3. Top-P (at temperature 0.7)
- 0.3: Tight, safe words; less drift.
- 0.95: Wider vocabulary; more creative, needs guardrails.

## 4. Recommended Settings
- Extraction: temperature 0.0, top_p 0.2, CoT Off
- Summarisation: temperature 0.3, top_p 0.8, CoT Off
- Brainstorming: temperature 0.9, top_p 0.95, CoT Optional

## 5. When CoT Wastes Tokens
- Simple lookups, JSON/schema formatting, 1-step math, fast chat, and basic brainstorming.
-
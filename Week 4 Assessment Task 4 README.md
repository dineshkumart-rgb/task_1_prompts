# Week 4 Assessment - Prompt Engineering Toolkit (Task 4)

## Summary Metrics (Offline / Baseline Check)
- **Classification (temp=0):** v1, v2, v3 evaluated on 15 golden tickets (Billing/Technical/Account + priority).
- **Chain-of-Thought:** 5 word problems compared with vs without `"Think step by step"`.
- **Sampling:** 5 runs each at `temp=0, 0.7, 1.2`; `top_p=0.3` vs `top_p=0.95`.
- **Structured Output (Pydantic):** Plain extraction invalid count vs JSON-mode `0/5` invalid.

## Bad Prompt Rewrites
1. `"Fix this text"` -> Grammar-only rewrite preserving meaning, no extra commentary.
2. `"Summarize docs"` -> 3-bullet summary scoped to SLA, pricing, and limits.
3. `"Extract info"` -> Strict JSON schema `{name, skills[], years_experience}`.
4.

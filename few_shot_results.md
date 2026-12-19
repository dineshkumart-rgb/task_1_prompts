

| Examples | Accuracy | Tokens per call |
| --- | --- | --- |
| 0-shot | 100% | 20 |
| 2-shot | 100% | 60 |
| 3-shot | 100% | 78 |
| 5-shot | 100% | 114 |
| 3-shot-wrong | 90% | 78 |

- Ambiguous / overlapping tickets (security vs billing, shipping vs general) are handled by the few-shot examples.
- Shot order shifts recency bias; injecting one wrong example drops accuracy on matching tickets.

- **3-shot** balances accuracy and token cost better than 5-shot overhead.

1. Strict JSON/label schemas need concrete demonstrations.
2. Ambiguous tickets require tie-breaking precedents.
3. Domain priority rules are clearer with examples than prose.
4. Smaller models stay more consistent with few-shot examples.
5.
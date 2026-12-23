# Week 4 Day 5 Task 2 - Error Handling and Timeouts Submission
Submitted by: Dinesh Kumar

| Failure case | Status code | Message |
| :--- | :--- | :--- |
| LLM timeout (after retries) | 503 | The AI model took too long to respond. Please try again. |
| LLM rate limit (after retries) | 503 | LLM provider is rate-limiting requests right now. Please retry shortly. |
| Invalid JSON from LLM (after retries) | 502 | Received an invalid response format from the AI service. |
| Resume exceeds token limit | 413 | Resume exceeds maximum limit of 10 tokens. |
| Missing resume / job description | 422 | Both job_description and resume content are required. |

Note: Token limit (413) was verified by temporarily setting MAX_RESUME_TOKENS=10 during manual testing.

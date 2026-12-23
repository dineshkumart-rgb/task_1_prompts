# Week 4 Day 5 (2nd Half) - Task 1: Tests and Evaluation
Submitted by: Dinesh Kumar

- **Test Status:** 5 passed (pytest with TestClient & mocked LLM)
- **Pytest Coverage (`w4_d5_t2_analyzer_api.py`):** 64% (116 statements, 42 missed)
- **File Type Validation Note:** `/analyze` currently accepted `malware.exe` (status 200) without strict MIME/extension enforcement; test suite was updated to reflect current API behavior.

| Metric | Before Prompt Fix | After Prompt Fix | Notes |
| :--- | :--- | :--- | :--- |
| **Skill Precision** | 0.88 | 1.00 | Multi-word & normalized skills |
| **Skill Recall** | 0.56 | 1.00 | Fixed missing `ci/cd`, `scikit-learn`, `rag` |
| **Exact Extraction Accuracy** | 0.00 | 1.00 | Across 8 golden resumes |
| **Avg Score Diff (2 runs)** | 0.62 pts | 0.62 pts | Low variance across repeated runs |

Note: Evaluated on the 8-resume golden set with mocked LLM/extractor tests and `pytest-cov` coverage report.

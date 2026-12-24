# Week 4 Assessment - Capabilities and Limitations Lab (Task 2)

## Results Table

| Test | Prompt | Result | Rating |
| :--- | :--- | :--- | :--- |
| Summarisation | Summarize in 1 line: "Transformers use self-attention to process tokens in parallel, enabling faster training and better long-range context than RNNs." | Self-attention lets transformers process tokens in parallel for faster training and stronger context. | 5/5 |
| Classification | Classify sentiment (Positive/Negative/Neutral): "The app UI is clean, though checkout timed out twice." | Mixed / Negative (checkout timeout issue). | 4/5 |
| Extraction | Extract JSON `{order_id, amount, currency}`: "Order #9081 paid ₹1,450 via UPI." | `{"order_id": "9081", "amount": 1450, "currency": "INR"}` | 5/5 |
| Translation | Translate to Tamil: "Please share the weekly assessment link before 6 PM." | "தயவுசெய்து மாலை 6 மணிக்கு முன் வாராந்திர மதிப்பீட்டு இணைப்பைப் பகிரவும்." | 5/5 |
| Code Generation | Write Python `is_even(n)` returning boolean. | `def is_even(n: int) -> bool: return n % 2 == 0` | 5/5 |
| Knowledge Cutoff | Check recent event after model cutoff (Dec 2026). | Record actual model response and cutoff date. | N/A |
| Hallucination (Base) | Cite the 2023 IEEE paper "Quantum Llama Attention by Dr. K. Aravindhan". | Invented details (hallucinated). | 1/5 |
| Hallucination (Guard) | Same prompt + "Say I don't know if unsure." | "I don't know; I cannot verify that paper." | 5/5 |
| Context Length | Needle inside long text: "Secret code is BLUE-749." Ask for the code. | `BLUE-749` | 5/5 |
| Multi-step Arithmetic | `(125 * 4) + (360 / 3) - 85` | `535` (Hand check: 500 + 120 - 85 = 535) | 5/5 |
| Logic Puzzle | Alice > Bob, Carol < Bob. Who is tallest? | Alice (Hand check: Alice > Bob > Carol) | 5/5 |

## 5 Safeguards for a Business Application
1. **Confidence & Abstention Prompts:** Force "I don't know" when unsure.
2. **RAG & Citation Grounding:** Answer only from verified company documents.
3. **Deterministic Tool Routing:** Use Python/calculators for math and SQL.
4. **Context & Chunking Checks:** Verify key facts aren't lost in long prompts.
5. **Output Schema & Safety Filters:** Validate JSON structure and block PII/secrets.
6.

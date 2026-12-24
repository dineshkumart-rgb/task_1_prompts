# Week 4 Assessment - Models, Tokens and Cost (Task 1)

## Model Comparison Table

| Family | Owner | Weights | Context Window (typical flagship) | Strengths |
| :--- | :--- | :--- | :--- | :--- |
| **GPT** | OpenAI | Closed | 128k+ tokens | Strong reasoning, coding, tool use, structured outputs |
| **Claude** | Anthropic | Closed | 200k tokens | Long-context analysis, nuanced writing, agentic coding |
| **Llama** | Meta | Open | 128k tokens | Self-hosting, data privacy, fine-tuning flexibility |
| **Gemini** | Google | Closed | 1M+ tokens | Native multimodality, huge context window, ecosystem integration |

## Cost Assumption
- Monthly calculation uses `1000 chats/day * 30 days` with `1500 input` and `400 output` tokens per chat.
- Replace `price_in` and `price_out` in `week4_assessment_task1.py` with the exact official rates you cite.

## Model Recommendations (5 Lines)
1. **Public customer-support bot — Gemini / GPT (managed API):** High uptime, fast latency, strong instruction following, and predictable per-token billing without GPU ops.
2. **Private on-premise tool — Llama (self-hosted):** Keeps sensitive company data inside the firewall with zero external API leakage.
3. **Compliance & control:** Full control over weights, VPC isolation, and audit logs for internal docs.
4. **Cost trade-off:** Upfront GPU hardware cost is high, so only worth it at steady volume.
5. **Hybrid option:** Route routine tickets to a small local model and escalate edge cases if needed.

## Note on API Key
API key not provided yet; pricing uses placeholder rates to be updated with official docs.

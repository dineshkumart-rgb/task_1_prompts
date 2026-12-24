import json
import tiktoken

enc = tiktoken.get_encoding("cl100k_base")

texts = {
    "sentence": "LLMs process text as tokens before generating answers.",
    "paragraph": (
        "Transformer models rely on self-attention to weigh relationships across "
        "tokens in a sequence. Context windows cap how much text fits at once, "
        "and pricing scales with both input and output tokens."
    ),
    "page": ("Support ticket analysis and structured extraction pipeline. " * 45).strip(),
    "json": json.dumps({"ticket_id": 1042, "priority": "high", "tags": ["billing", "api"]}),
    "tamil_sentence": "இன்றைய அசைன்மென்ட்டை வேகமாக முடித்து GitHub-ல் சேமிப்போம்.",
}

print(f"{'Type':<15} {'Words':<7} {'Tokens':<8} {'Words/Tok':<10} {'8k':<6} {'128k':<6}")
print("-" * 60)
for name, text in texts.items():
    words = len(text.split())
    tokens = len(enc.encode(text))
    wpt = round(words / tokens, 3) if tokens else 0
    fit_8k = "Yes" if tokens <= 8192 else "No"
    fit_128k = "Yes" if tokens <= 131072 else "No"
    print(f"{name:<15} {words:<7} {tokens:<8} {wpt:<10} {fit_8k:<6} {fit_128k:<6}")


def estimate_cost(input_tokens: int, output_tokens: int, price_in: float, price_out: float) -> float:
    """Prices are per 1M tokens."""
    return (input_tokens / 1_000_000) * price_in + (output_tokens / 1_000_000) * price_out


# Example rates (USD per 1M tokens) -> replace with your chosen official rates
price_in = 0.15
price_out = 0.60

chats_per_day = 1000
days_per_month = 30
total_in = chats_per_day * days_per_month * 1500
total_out = chats_per_day * days_per_month * 400

monthly_cost = estimate_cost(total_in, total_out, price_in, price_out)
print(f"\nMonthly Input Tokens:  {total_in:,}")
print(f"Monthly Output Tokens: {total_out:,}")
print(f"Estimated Monthly Cost (@ ${price_in}/in, ${price_out}/out per 1M): ${monthly_cost:.2f}")
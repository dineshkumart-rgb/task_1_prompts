import matplotlib.pyplot as plt
import numpy as np

np.random.seed(42)


def softmax_rows(x: np.ndarray) -> np.ndarray:
    shifted = x - np.max(x, axis=-1, keepdims=True)
    exp_vals = np.exp(shifted)
    return exp_vals / np.sum(exp_vals, axis=-1, keepdims=True)


# 1. Single-head self-attention (4 tokens, d_k = 4)
seq_len, d_model = 4, 8
d_k = 4
X = np.random.randn(seq_len, d_model)

W_q = np.random.randn(d_model, d_k) * 0.5
W_k = np.random.randn(d_model, d_k) * 0.5
W_v = np.random.randn(d_model, d_k) * 0.5

Q = X @ W_q
K = X @ W_k
V = X @ W_v

scores = (Q @ K.T) / np.sqrt(d_k)
attn_weights = softmax_rows(scores)
single_head_out = attn_weights @ V

print("4x4 Attention Matrix:")
print(np.round(attn_weights, 4))
print("Row sums:", np.round(attn_weights.sum(axis=-1), 6))
assert np.allclose(attn_weights.sum(axis=-1), 1.0)

# 2. Extend to 2 heads + concatenate + output projection
num_heads = 2
head_dim = d_k
head_outputs = []

for _ in range(num_heads):
    wq_h = np.random.randn(d_model, head_dim) * 0.5
    wk_h = np.random.randn(d_model, head_dim) * 0.5
    wv_h = np.random.randn(d_model, head_dim) * 0.5
    q_h, k_h, v_h = X @ wq_h, X @ wk_h, X @ wv_h
    w_h = softmax_rows((q_h @ k_h.T) / np.sqrt(head_dim))
    head_outputs.append(w_h @ v_h)

concat_heads = np.concatenate(head_outputs, axis=-1)  # (4, 8)
W_o = np.random.randn(num_heads * head_dim, d_model) * 0.5
mha_out = concat_heads @ W_o
print("Multi-head output shape:", mha_out.shape)


# 3. Sinusoidal positional encoding (10 positions, 8 dimensions)
def sinusoidal_pe(max_len: int, d_model_pe: int) -> np.ndarray:
    positions = np.arange(max_len)[:, np.newaxis]
    dims = np.arange(d_model_pe)[np.newaxis, :]
    angles = positions / np.power(10000, (2 * (dims // 2)) / d_model_pe)
    pe = np.zeros((max_len, d_model_pe))
    pe[:, 0::2] = np.sin(angles[:, 0::2])
    pe[:, 1::2] = np.cos(angles[:, 1::2])
    return pe


pe = sinusoidal_pe(10, 8)
plt.figure(figsize=(8, 4))
plt.imshow(pe, aspect="auto", cmap="viridis")
plt.colorbar(label="Encoding Value")
plt.xlabel("Dimension (0-7)")
plt.ylabel("Position (0-9)")
plt.title("Sinusoidal Positional Encoding (10 x 8)")
plt.tight_layout()
plt.savefig("positional_encoding_10x8.png", dpi=150)
plt.close()
print("Saved positional_encoding_10x8.png")

# 4. Hugging Face fill-mask (BERT) & text-generation (GPT-2)
try:
    from transformers import pipeline

    fill_mask = pipeline("fill-mask", model="bert-base-uncased")
    mask_res = fill_mask("Transformers rely on [MASK] attention.")[0]
    print("BERT fill-mask:", mask_res["sequence"], "| score:", round(mask_res["score"], 4))

    generator = pipeline("text-generation", model="gpt2")
    gen_res = generator(
        "Self-attention helps models",
        max_new_tokens=20,
        num_return_sequences=1,
        do_sample=False,
    )[0]["generated_text"]
    print("GPT-2 generation:", gen_res)
except Exception as exc:
    print("Hugging Face check skipped (install transformers/torch or check network):", exc)
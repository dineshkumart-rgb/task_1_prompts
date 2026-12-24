# Week 4 Assessment - Transformer Concepts in Code (Task 3)

## Encoder-Only vs Decoder-Only & Why Transformers Replaced RNNs
1. **Encoder-only (e.g., BERT)** uses bidirectional attention across all tokens at once, making it strong for classification, extraction, and masked-token tasks.
2. **Decoder-only (e.g., GPT-2)** uses causal (left-to-right) masking so each token attends only to prior tokens, making it ideal for autoregressive text generation.
3. **Why Transformers replaced RNNs:** RNNs process tokens sequentially, creating a bottleneck for long-range dependencies and blocking GPU parallelization.
4. **Parallelism & speed:** Self-attention computes token interactions simultaneously across the sequence during training.
5. **Direct context routing:** Any two tokens connect in O(1) attention hops instead of degrading through recurrent hidden states.
6. **Positional encoding:** Sinusoidal or learned embeddings restore sequence order without recurrence.

## Expected Output Check
- **Attention weights (4x4):** Every row sums to `1.0` (verified via `np.allclose(attn_weights.sum(axis=-1), 1.0)`).
- **Plot:** `positional_encoding_10x8.png` (optional local artifact; keep repo clean of large binaries if not required).
-

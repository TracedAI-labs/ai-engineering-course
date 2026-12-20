"""Lesson 17: scaled dot-product self-attention with a causal mask (numpy only)."""
import numpy as np

print("TOY - hand-built embeddings, not a trained model")

words = "flight 740 to lisbon cancelled need to arrive tomorrow noon".split()
n, d = len(words), 8
TRAVEL, TIME = 0, 1                                   # shared feature dimensions
rng = np.random.default_rng(0)
X = 0.1 * rng.standard_normal((n, d))                 # small noise everywhere
for i, word in enumerate(words):
    if word in ("flight", "lisbon", "arrive"): X[i, TRAVEL] += 3.0
    if word in ("need", "tomorrow", "noon"):   X[i, TIME] += 3.0

Wq = Wk = Wv = np.eye(d)
Q, K, V = X @ Wq, X @ Wk, X @ Wv
scores = Q @ K.T / np.sqrt(d)                         # scaled dot product
future = np.triu(np.ones((n, n), dtype=bool), k=1)    # causal mask: no looking ahead
scores = np.where(future, -np.inf, scores)

def softmax(z):
    z = z - z.max(axis=-1, keepdims=True)             # stable: largest exponent is 0
    e = np.exp(z)
    return e / e.sum(axis=-1, keepdims=True)

weights = softmax(scores)
assert np.allclose(weights.sum(axis=-1), 1.0), "each row must sum to 1"
output = weights @ V                                  # contextualised vectors

col = max(map(len, words)) + 1
print(" " * col + "".join(f"{w:>{col}}" for w in words))
for word, row in zip(words, weights):
    print(f"{word:>{col}}" + "".join(f"{p:>{col}.2f}" for p in row))

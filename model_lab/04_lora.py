"""Lesson 19: LoRA - train a small low-rank adapter beside a frozen weight matrix."""
import numpy as np

# 1) Parameter counts: full matrix vs adapter r*(d+k). Arithmetic only, nothing allocated.
d = k = 4096
full = d * k
print(f"full {d}x{k}: {full:,} params")
for r in (1, 4, 8, 16, 64):
    n = r * (d + k)
    print(f"  LoRA r={r:<2}: {n:>7,} params ({100 * n / full:.3f}% of full)")

# 2) Toy: recover a hidden rank-2 change to a frozen 32x32 matrix.
rng = np.random.default_rng(0)
dim, r, N, lr = 32, 2, 256, 0.01
alpha = r
scale = alpha / r
W0 = rng.normal(size=(dim, dim))                                      # frozen
W0_before = W0.copy()
hidden = 0.1 * rng.normal(size=(dim, r)) @ rng.normal(size=(r, dim))  # rank-2 change
X = rng.normal(size=(dim, N))                                         # inputs as columns
Y = (W0 + hidden) @ X                                                 # targets

A = rng.normal(0, 0.01, size=(r, dim))  # trainable
B = np.zeros((dim, r))                  # trainable, zero so the adapter starts as a no-op

def forward(X):
    return W0 @ X + scale * (B @ (A @ X))

assert np.allclose(forward(X), W0 @ X), "adapter must be a no-op at step 0"
print("\nstep 0 output equals W0 @ x: OK")

for step in range(1001):
    err = forward(X) - Y
    if step % 100 == 0:
        print(f"step {step:4d}  loss {(err ** 2).sum(0).mean():.3e}")
    G = 2 * scale * err @ X.T / N        # dLoss/d(BA); W0 gets no update
    gA, gB = B.T @ G, G @ A.T
    A -= lr * gA
    B -= lr * gB

assert np.array_equal(W0, W0_before), "W0 changed!"
print("W0 unchanged: OK")

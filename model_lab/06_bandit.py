"""Lesson 21: gradient bandit picking a reply strategy (numpy only)."""
import numpy as np

STRATEGIES = ["seat-first, brief", "apologise 3x, then offer", "long friendly prose"]
P_REWARD = np.array([0.8, 0.3, 0.5])  # INVENTED success rates, not measured data
ALPHA, STEPS = 0.1, 500

rng = np.random.default_rng(0)
H = np.zeros(3)   # preferences, start at zero -> uniform policy
baseline = 0.0    # running mean of rewards seen so far


def softmax(h):
    e = np.exp(h - h.max())
    return e / e.sum()


print("NOTE: the reward rates 0.8 / 0.3 / 0.5 are invented for this demo.\n")
print(f"{'step':>4}  " + "  ".join(f"{s:>24}" for s in STRATEGIES))

for t in range(STEPS + 1):
    pi = softmax(H)
    if t % 100 == 0:
        print(f"{t:>4}  " + "  ".join(f"{p:>24.3f}" for p in pi))
    if t == STEPS:
        break
    a = rng.choice(3, p=pi)                    # sample a strategy from the policy
    R = float(rng.random() < P_REWARD[a])      # Bernoulli reward: 1 = customer happy
    H += ALPHA * (R - baseline) * (np.eye(3)[a] - pi)
    baseline += (R - baseline) / (t + 1)       # incremental running mean

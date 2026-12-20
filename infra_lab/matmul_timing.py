"""Time a float32 matrix multiplication three ways: Python loop, numpy (CPU), torch (Apple GPU)."""
import time

import numpy as np
import torch


def random_pair(n):
    rng = np.random.default_rng(0)
    return rng.random((n, n), dtype=np.float32), rng.random((n, n), dtype=np.float32)


def report(label, n, seconds):
    print(f"{label:<20} n={n:<5} {seconds:9.4f} s {2 * n**3 / seconds / 1e9:10.3f} GFLOP/s")


n = 128  # small, because the pure-Python loop is slow
A, B = (m.tolist() for m in random_pair(n))  # float32 values held in Python lists
C = [[0.0] * n for _ in range(n)]
start = time.perf_counter()
for i in range(n):
    for j in range(n):
        C[i][j] = sum(A[i][k] * B[k][j] for k in range(n))
report("python triple loop", n, time.perf_counter() - start)

n = 2048
A, B = random_pair(n)
start = time.perf_counter()
C = A @ B
report("numpy A @ B (cpu)", n, time.perf_counter() - start)

if torch.backends.mps.is_available():
    A_gpu, B_gpu = torch.from_numpy(A).to("mps"), torch.from_numpy(B).to("mps")
    C_gpu = A_gpu @ B_gpu  # warm-up run, not timed
    torch.mps.synchronize()
    start = time.perf_counter()
    C_gpu = A_gpu @ B_gpu
    torch.mps.synchronize()  # wait for the GPU to finish before stopping the clock
    report("torch A @ B (mps)", n, time.perf_counter() - start)
else:
    print("MPS is not available: skipping the Apple GPU timing.")

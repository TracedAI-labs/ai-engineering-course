"""Time a tiny MLP at several batch sizes to show how batching changes per-item cost."""
import time

import torch
from torch import nn

PASSES = 20
device = "mps" if torch.backends.mps.is_available() else "cpu"
model = nn.Sequential(nn.Linear(1024, 4096), nn.GELU(), nn.Linear(4096, 1024)).to(device).eval()


def sync():
    if device == "mps":
        torch.mps.synchronize()  # wait for queued GPU work to finish


print(f"device: {device}, {PASSES} forward passes per batch size")
print(f"{'batch':>5} {'ms/batch':>10} {'ms/item':>10} {'items/s':>12}")
with torch.inference_mode():
    for batch_size in (1, 8, 64):
        x = torch.randn(batch_size, 1024, device=device)
        model(x)  # warm-up run, not timed
        sync()
        start = time.perf_counter()
        for _ in range(PASSES):
            model(x)
        sync()
        seconds_per_batch = (time.perf_counter() - start) / PASSES
        ms_per_batch = seconds_per_batch * 1000
        print(f"{batch_size:>5} {ms_per_batch:>10.3f} {ms_per_batch / batch_size:>10.4f} "
              f"{batch_size / seconds_per_batch:>12.0f}")

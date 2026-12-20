# infra_lab (Lab 5)

Small scripts for building intuition about ML infrastructure: compute, memory, cost, and caching.

Runs on a Mac laptop with an Apple GPU (PyTorch `mps` backend). There is no NVIDIA GPU and no CUDA here, so scripts use `mps` when available and fall back to `cpu`.

## Scripts

| Script | Purpose |
| --- | --- |
| `matmul_timing.py` | Time matrix multiplication at different sizes |
| `batch_timing.py` | Time work at different batch sizes |
| `devices.py` | Report which compute devices are available (`cpu`, `mps`) |
| `memory_calc.py` | Estimate memory needed for a model's parameters |
| `cost_breakeven.py` | Compare pay-per-use against fixed-cost hardware and find the break-even point |
| `cache_demo.py` | Show the effect of caching on repeated work |

## Prices

Any prices in this lab are dated examples from 2026-12-19, not current quotes. Check the provider's pricing page before relying on them.

## Setup

`numpy` and `torch` are in the project `requirements.txt`. Install from the project root:

```
pip install -r requirements.txt
```

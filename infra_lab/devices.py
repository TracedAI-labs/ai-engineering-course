"""Report this machine's compute devices and which one the lab will use."""
import os
import platform

import torch

mps_available = torch.backends.mps.is_available()
device = "mps" if mps_available else "cpu"

rows = [
    ("machine", platform.machine()),
    ("cpu cores", os.cpu_count()),
    ("torch version", torch.__version__),
    ("cuda available", torch.cuda.is_available()),
    ("cuda version (build)", torch.version.cuda),
    ("mps built", torch.backends.mps.is_built()),
    ("mps available", mps_available),
    ("lab device", device),
]
for label, value in rows:
    print(f"{label:<22} {value}")

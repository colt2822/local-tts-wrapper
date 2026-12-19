"""8 GB consumer GPU VRAM guard with graceful CPU fallback."""
from __future__ import annotations

import shutil
import subprocess


def query_free_vram_mib(gpu_index: str = "0") -> int | None:
    """Query free GPU VRAM in MiB via nvidia-smi, or return None if unavailable."""
    if not shutil.which("nvidia-smi"):
        return None
    try:
        out = subprocess.check_output(
            [
                "nvidia-smi",
                "-i",
                str(gpu_index),
                "--query-gpu=memory.free",
                "--format=csv,noheader,nounits",
            ],
            text=True,
            timeout=10,
            stderr=subprocess.DEVNULL,
        )
        return int(out.strip().splitlines()[0].strip())
    except (OSError, ValueError, IndexError, subprocess.SubprocessError):
        return None


def select_device(
    requested: str = "auto",
    *,
    min_free_vram_mib: int = 6000,
    gpu_index: str = "0",
) -> str:
    """Select 'cuda' or 'cpu', falling back to 'cpu' in 'auto' mode if VRAM is insufficient."""
    req = requested.strip().lower()
    if req == "cpu":
        return "cpu"
    free_mib = query_free_vram_mib(gpu_index=gpu_index)
    if req == "cuda":
        if free_mib is None:
            raise RuntimeError("CUDA requested but nvidia-smi is unavailable")
        if free_mib < min_free_vram_mib:
            raise RuntimeError(f"GPU has {free_mib} MiB free; requires {min_free_vram_mib} MiB")
        return "cuda"
    # auto mode: graceful CPU fallback
    if free_mib is not None and free_mib >= min_free_vram_mib:
        return "cuda"
    return "cpu"

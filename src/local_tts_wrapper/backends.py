"""Pluggable TTS backends (MockBackend for offline tests, CommandBackend for local engines)."""
from __future__ import annotations

import math
import struct
import subprocess
from abc import ABC, abstractmethod
from pathlib import Path

from .config import TTSConfig
from .wav_io import write_wav


class TTSBackend(ABC):
    """Abstract base class for local TTS synthesis backends."""

    @abstractmethod
    def synthesize_take(self, text: str, voice: str, out_wav: Path, device: str) -> dict:
        """Synthesize `text` to `out_wav` and return metadata dict."""


class MockBackend(TTSBackend):
    """Deterministic stdlib sine-wave PCM generator for offline testing."""

    def __init__(self, sample_rate: int = 22050) -> None:
        self.sample_rate = sample_rate

    def synthesize_take(self, text: str, voice: str, out_wav: Path, device: str) -> dict:
        duration_s = max(0.15, min(2.0, 0.04 * len(text.split())))
        n_frames = int(self.sample_rate * duration_s)
        freq = 220.0 + (sum(ord(c) for c in voice) % 110)
        frames = bytearray()
        for i in range(n_frames):
            sample = int(8000 * math.sin(2.0 * math.pi * freq * i / self.sample_rate))
            frames.extend(struct.pack("<h", sample))
        write_wav(out_wav, bytes(frames), self.sample_rate)
        return {"duration_s": round(duration_s, 3), "device": device, "backend": "mock"}


class CommandBackend(TTSBackend):
    """Subprocess wrapper for any local CLI TTS engine."""

    def __init__(self, command: tuple[str, ...]) -> None:
        if not command:
            raise ValueError("CommandBackend requires a non-empty command template")
        self.command = command

    def synthesize_take(self, text: str, voice: str, out_wav: Path, device: str) -> dict:
        cmd = [
            part.format(text=text, voice=voice, out=str(out_wav), device=device)
            for part in self.command
        ]
        subprocess.run(cmd, check=True, timeout=300)
        return {"device": device, "backend": "command"}


def create_backend(config: TTSConfig) -> TTSBackend:
    """Instantiate the configured TTS backend."""
    name = config.backend.strip().lower()
    if name == "mock":
        return MockBackend(sample_rate=config.sample_rate)
    if name == "command":
        return CommandBackend(config.command)
    raise ValueError(f"Unknown TTS backend: {config.backend!r}")

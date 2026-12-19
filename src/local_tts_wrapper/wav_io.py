"""Stdlib WAV read/write and silence-gap concatenation."""
from __future__ import annotations

import wave
from pathlib import Path


def read_wav(path: str | Path) -> tuple[bytes, int]:
    with wave.open(str(path), "rb") as wf:
        return wf.readframes(wf.getnframes()), wf.getframerate()


def write_wav(path: str | Path, pcm: bytes, sample_rate: int = 22050) -> None:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(p), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(pcm)


def concat_wavs(paths: list[Path], out_path: Path, gap_ms: int = 400) -> list[tuple[float, float]]:
    """Concatenate mono 16-bit WAV files with `gap_ms` silence between takes."""
    if not paths:
        raise ValueError("No WAV takes to concatenate")
    combined = bytearray()
    spans: list[tuple[float, float]] = []
    rate = 22050
    cursor_s = 0.0

    for idx, p in enumerate(paths):
        pcm, rate = read_wav(p)
        dur_s = len(pcm) / (2 * rate)
        spans.append((round(cursor_s, 3), round(cursor_s + dur_s, 3)))
        combined.extend(pcm)
        cursor_s += dur_s
        if idx < len(paths) - 1 and gap_ms > 0:
            silence_frames = int(rate * (gap_ms / 1000.0))
            combined.extend(b"\x00\x00" * silence_frames)
            cursor_s += silence_frames / rate

    write_wav(out_path, bytes(combined), rate)
    return spans

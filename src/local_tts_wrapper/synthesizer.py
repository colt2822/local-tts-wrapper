"""High-level TTS synthesizer with SHA-256 take caching and sidecar JSON report."""
from __future__ import annotations

import hashlib
import json
import tempfile
from pathlib import Path
from typing import Any

from .backends import TTSBackend, create_backend
from .config import TTSConfig
from .device import select_device
from .text import apply_pronunciation, split_into_takes
from .wav_io import concat_wavs


class Synthesizer:
    """Synthesizes narration into a single WAV + JSON timing report."""

    def __init__(self, config: TTSConfig, backend: TTSBackend | None = None) -> None:
        self.config = config
        self.backend = backend or create_backend(config)

    def synthesize(
        self,
        text: str,
        out_wav: str | Path,
        *,
        voice: str | None = None,
        device: str | None = None,
        cache_dir: str | Path | None = None,
    ) -> dict[str, Any]:
        active_voice = voice or self.config.voice
        active_device = select_device(
            device or self.config.device,
            min_free_vram_mib=self.config.min_free_vram_mib,
        )
        takes = split_into_takes(text, max_words=self.config.max_words_per_take)
        if not takes:
            raise ValueError("Input text produced zero takes")

        out_path = Path(out_wav)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        cache = Path(cache_dir) if cache_dir else out_path.parent / "tts_cache"
        cache.mkdir(parents=True, exist_ok=True)

        take_paths: list[Path] = []
        metas: list[dict[str, Any]] = []
        for take_text in takes:
            spoken = apply_pronunciation(take_text, self.config.pronunciation)
            key = hashlib.sha256(
                json.dumps([self.config.backend, active_voice, spoken]).encode("utf-8")
            ).hexdigest()[:24]
            cached_wav = cache / f"{key}.wav"
            cached_meta = cache / f"{key}.json"
            if cached_wav.is_file() and cached_meta.is_file():
                meta = json.loads(cached_meta.read_text(encoding="utf-8"))
                meta["cached"] = True
            else:
                with tempfile.TemporaryDirectory(dir=cache) as tmp:
                    tmp_wav = Path(tmp) / "take.wav"
                    meta = self.backend.synthesize_take(spoken, active_voice, tmp_wav, active_device)
                    tmp_wav.replace(cached_wav)
                meta["cached"] = False
                cached_meta.write_text(json.dumps(meta), encoding="utf-8")
            take_paths.append(cached_wav)
            metas.append(meta)

        spans = concat_wavs(take_paths, out_path, gap_ms=self.config.gap_ms)
        report = {
            "voice": active_voice,
            "device": active_device,
            "backend": self.config.backend,
            "out_wav": str(out_path),
            "takes": [
                {"text": t, "start_s": s, "end_s": e, "cached": m.get("cached", False)}
                for t, (s, e), m in zip(takes, spans, metas)
            ],
        }
        out_path.with_suffix(".json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
        return report

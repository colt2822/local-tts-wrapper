"""TOML/JSON configuration loading for local-tts-wrapper."""
from __future__ import annotations

import ast
import json
try:
    import tomllib
except ModuleNotFoundError:  # Python 3.10 fallback
    tomllib = None  # type: ignore[assignment]
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


def _loads_toml(text: str) -> dict[str, Any]:
    """Load TOML text using stdlib tomllib (3.11+) or a minimal 3.10 fallback."""
    if tomllib is not None:
        return tomllib.loads(text)
    root: dict[str, Any] = {}
    cur = root
    for raw in text.splitlines():
        line = raw.split("#", 1)[0].strip()
        if not line:
            continue
        if line.startswith("[") and line.endswith("]"):
            sec = line[1:-1].strip()
            cur = root
            for part in sec.split("."):
                cur = cur.setdefault(part.strip(), {})
        elif "=" in line:
            k, v = (part.strip() for part in line.split("=", 1))
            if v in ("true", "false"):
                cur[k] = v == "true"
            else:
                cur[k] = ast.literal_eval(v)
    return root


@dataclass(frozen=True)
class TTSConfig:
    """Configuration for local TTS synthesis."""

    backend: str = "mock"
    voice: str = "narrator"
    device: str = "auto"
    min_free_vram_mib: int = 6000
    gap_ms: int = 400
    max_words_per_take: int = 34
    sample_rate: int = 22050
    command: tuple[str, ...] = ()
    pronunciation: dict[str, str] = field(default_factory=dict)


def load_config(path: str | Path) -> TTSConfig:
    """Load TTSConfig from a .toml or .json file."""
    p = Path(path)
    suffix = p.suffix.lower()
    if suffix == ".toml":
        data: dict[str, Any] = _loads_toml(p.read_text(encoding="utf-8"))
        if "tts" in data and isinstance(data["tts"], dict):
            data = data["tts"]
    elif suffix == ".json":
        data = json.loads(p.read_text(encoding="utf-8"))
    else:
        raise ValueError(f"Unsupported config format: {p.suffix}")

    return TTSConfig(
        backend=str(data.get("backend", "mock")),
        voice=str(data.get("voice", "narrator")),
        device=str(data.get("device", "auto")),
        min_free_vram_mib=int(data.get("min_free_vram_mib", 6000)),
        gap_ms=int(data.get("gap_ms", 400)),
        max_words_per_take=int(data.get("max_words_per_take", 34)),
        sample_rate=int(data.get("sample_rate", 22050)),
        command=tuple(str(x) for x in (data.get("command") or ())),
        pronunciation={str(k): str(v) for k, v in (data.get("pronunciation") or {}).items()},
    )

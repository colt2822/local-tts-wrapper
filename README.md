# local-tts-wrapper

[![CI](https://github.com/colt2822/local-tts-wrapper/actions/workflows/ci.yml/badge.svg)](https://github.com/colt2822/local-tts-wrapper/actions/workflows/ci.yml)
[![License: Apache-2.0](https://img.shields.io/badge/License-Apache--2.0-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)

Local TTS synthesis wrapper tuned for 8 GB consumer GPUs with automatic CPU fallback and an offline mock backend. Python 3.10+, zero runtime dependencies.

## Problem

Running local neural TTS on 8 GB GPUs fails unpredictably when another process holds VRAM, and re-rendering long scripts from scratch wastes time.

## Architecture

```text
  input text ──▶ text.py (sentence chunking + pronunciation)
                    │
                    ▼
              device.py (nvidia-smi VRAM guard: >=6000 MiB -> cuda, else cpu)
                    │
                    ▼
           synthesizer.py (SHA-256 take cache)
             ├── hit  ──▶ cached WAV take
             └── miss ──▶ backends.py (MockBackend / CommandBackend)
                    │
                    ▼
             wav_io.py (concatenate takes + silence gaps) ──▶ out.wav + out.json
```

- **Device Guard (`device.py`)**: Queries free VRAM via `nvidia-smi` and falls back to `cpu` in `auto` mode when free VRAM is below `min_free_vram_mib` (default 6000 MiB).
- **Text Chunking (`text.py`)**: Splits narration into sentence-bounded takes and applies pronunciation overrides.
- **Backends (`backends.py`)**: `MockBackend` (stdlib sine-wave PCM for offline tests) and `CommandBackend` (configurable subprocess wrapper).
- **Synthesizer (`synthesizer.py`)**: SHA-256 take caching, WAV concatenation with configurable silence gaps, and sidecar JSON timing reports.

## 60-Second Quickstart

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install .
local-tts --config examples/tts_config.toml --text-file examples/sample_narration.txt --out out.wav
```

Sample output:

```json
{
  "voice": "narrator",
  "device": "cpu",
  "backend": "mock",
  "out_wav": "out.wav",
  "takes": [
    {
      "text": "Welcome to the local synthesis pipeline.",
      "start_s": 0.0,
      "end_s": 0.24,
      "cached": false
    }
  ]
}
```

Licensed under Apache-2.0.

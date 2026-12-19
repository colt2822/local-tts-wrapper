# local-tts-wrapper

Local TTS synthesis wrapper tuned for 8 GB consumer GPUs with automatic CPU fallback and an offline mock backend. Python 3.10+, zero runtime dependencies.

## Problem

Running local neural TTS on 8 GB GPUs fails unpredictably when another process holds VRAM, and re-rendering long scripts from scratch wastes time.

## Architecture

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

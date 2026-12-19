"""CLI entrypoint for local-tts-wrapper."""
from __future__ import annotations

import argparse
import json
from dataclasses import replace
from pathlib import Path

from .config import TTSConfig, load_config
from .synthesizer import Synthesizer


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="local-tts",
        description="Local TTS synthesis wrapper tuned for 8 GB consumer GPUs.",
    )
    src = parser.add_mutually_exclusive_group(required=True)
    src.add_argument("--text", help="Inline text to synthesize.")
    src.add_argument("--text-file", type=Path, help="Path to UTF-8 text file.")
    parser.add_argument("--voice", default=None, help="Voice identifier.")
    parser.add_argument("--out", type=Path, required=True, help="Output WAV path.")
    parser.add_argument("--device", choices=("auto", "cuda", "cpu"), default=None)
    parser.add_argument("--config", type=Path, default=None, help="TOML or JSON config file.")
    parser.add_argument("--backend", choices=("mock", "command"), default=None)
    parser.add_argument("--cache-dir", type=Path, default=None)
    args = parser.parse_args(argv)

    cfg = load_config(args.config) if args.config else TTSConfig()
    if args.backend:
        cfg = replace(cfg, backend=args.backend)

    text = args.text if args.text is not None else args.text_file.read_text(encoding="utf-8")
    report = Synthesizer(cfg).synthesize(
        text,
        args.out,
        voice=args.voice,
        device=args.device,
        cache_dir=args.cache_dir,
    )
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

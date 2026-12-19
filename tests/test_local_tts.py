from __future__ import annotations

import json
import wave
from pathlib import Path

from local_tts_wrapper import Synthesizer, apply_pronunciation, load_config, select_device, split_into_takes
from local_tts_wrapper.cli import main as cli_main


def test_split_and_pronunciation() -> None:
    takes = split_into_takes("First sentence here. Second sentence is also quite short. Third sentence.", max_words=10)
    assert len(takes) >= 1
    assert apply_pronunciation("Use the SQL API.", {"SQL": "sequel", "API": "A P I"}) == "Use the sequel A P I."


def test_device_cpu_fallback(monkeypatch) -> None:
    monkeypatch.setattr("local_tts_wrapper.device.query_free_vram_mib", lambda gpu_index="0": 2048)
    assert select_device("auto", min_free_vram_mib=6000) == "cpu"

    monkeypatch.setattr("local_tts_wrapper.device.query_free_vram_mib", lambda gpu_index="0": 7500)
    assert select_device("auto", min_free_vram_mib=6000) == "cuda"


def test_synthesizer_mock_backend_and_cache(tmp_path: Path) -> None:
    repo_root = Path(__file__).resolve().parents[1]
    cfg = load_config(repo_root / "examples" / "tts_config.toml")
    out_wav = tmp_path / "out.wav"
    cache_dir = tmp_path / "cache"

    synth = Synthesizer(cfg)
    r1 = synth.synthesize("Hello world. Second take here.", out_wav, cache_dir=cache_dir)
    assert out_wav.is_file()
    assert out_wav.with_suffix(".json").is_file()
    assert r1["takes"][0]["cached"] is False

    with wave.open(str(out_wav), "rb") as wf:
        assert wf.getnframes() > 0

    r2 = synth.synthesize("Hello world. Second take here.", out_wav, cache_dir=cache_dir)
    assert r2["takes"][0]["cached"] is True


def test_cli_mock(tmp_path: Path, capsys) -> None:
    out_wav = tmp_path / "cli.wav"
    rc = cli_main([
        "--text", "Offline CLI synthesis check.",
        "--voice", "narrator",
        "--out", str(out_wav),
        "--device", "cpu",
        "--backend", "mock",
    ])
    assert rc == 0
    assert out_wav.is_file()
    data = json.loads(capsys.readouterr().out)
    assert data["device"] == "cpu"
    assert data["backend"] == "mock"

"""Local TTS synthesis wrapper tuned for 8 GB consumer GPUs."""

from .backends import CommandBackend, MockBackend, TTSBackend, create_backend
from .config import TTSConfig, load_config
from .device import query_free_vram_mib, select_device
from .synthesizer import Synthesizer
from .text import apply_pronunciation, split_into_takes

__all__ = [
    "CommandBackend",
    "MockBackend",
    "Synthesizer",
    "TTSBackend",
    "TTSConfig",
    "apply_pronunciation",
    "create_backend",
    "load_config",
    "query_free_vram_mib",
    "select_device",
    "split_into_takes",
]

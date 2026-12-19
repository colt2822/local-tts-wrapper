"""Sentence-aware take chunking and pronunciation respelling."""
from __future__ import annotations

import re


def split_into_takes(text: str, max_words: int = 34) -> list[str]:
    """Group sentences into takes bounded by `max_words`, folding tiny sentences."""
    normalized = " ".join(text.split())
    if not normalized:
        return []
    takes: list[str] = []
    for sentence in re.split(r"(?:(?<=[.!?])|(?<=[.!?][\"'”’]))\s+", normalized):
        if not sentence:
            continue
        if takes and (len(takes[-1].split()) + len(sentence.split()) <= max_words or len(sentence.split()) < 6):
            takes[-1] += " " + sentence
        else:
            takes.append(sentence)
    return takes


def apply_pronunciation(text: str, respell: dict[str, str]) -> str:
    """Apply whole-word pronunciation overrides without mutating captions."""
    out = text
    for written, spoken in respell.items():
        out = re.sub(rf"\b{re.escape(written)}\b", spoken, out)
    return out

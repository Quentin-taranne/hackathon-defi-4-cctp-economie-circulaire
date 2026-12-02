"""Label normalization shared by the core modules."""
from __future__ import annotations

import unicodedata


def normalize(label: str | None) -> str:
    """Case-, accent- and plural-insensitive form of a label (used for every comparison)."""
    if not label:
        return ""
    text = unicodedata.normalize("NFD", label.strip().lower())
    text = "".join(c for c in text if unicodedata.category(c) != "Mn")
    words = []
    for word in text.split():
        if len(word) > 3 and word[-1] in "sx":
            word = word[:-1]
        words.append(word)
    return " ".join(words)

"""Loading and splitting utilities for combo demonstrations."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

from .schema import ComboDemo


def load_jsonl(path: str | Path) -> list[ComboDemo]:
    demos: list[ComboDemo] = []
    with Path(path).open("r", encoding="utf-8") as f:
        for lineno, line in enumerate(f, 1):
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            try:
                demo = ComboDemo.from_dict(json.loads(line))
                demo.validate()
            except Exception as exc:  # noqa: BLE001 - surface file + line in error
                raise ValueError(f"{path}:{lineno}: {exc}") from exc
            demos.append(demo)
    return demos


def demo_bucket(demo_id: str) -> float:
    """Stable deterministic bucket in [0, 100)."""
    digest = hashlib.sha256(demo_id.encode("utf-8")).hexdigest()
    return int(digest[:8], 16) % 100


def train_val_split(
    demos: list[ComboDemo], val_percent: int = 20
) -> tuple[list[ComboDemo], list[ComboDemo]]:
    """Split by demo id, not by step, so one combo never leaks across splits."""
    if not 0 <= val_percent < 100:
        raise ValueError("val_percent must be in [0, 100)")
    train, val = [], []
    for demo in demos:
        (val if demo_bucket(demo.id) < val_percent else train).append(demo)
    # Tiny datasets may hash entirely into one bucket; keep both splits usable.
    if len(demos) >= 2 and not val:
        val.append(train.pop())
    if len(demos) >= 2 and not train:
        train.append(val.pop(0))
    return train, val

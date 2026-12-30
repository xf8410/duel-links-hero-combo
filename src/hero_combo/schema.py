"""Data schema for HERO deck combo research.

One JSONL line = one combo demonstration. A demonstration is a sequence of
(state_before_action, action) pairs, plus an optional final result. The schema
is intentionally game-version agnostic: card names are free-form strings so
Duel Links card reprints/translations do not break old datasets.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, field as dc_field
from typing import Any, Optional


@dataclass
class State:
    turn: int = 1
    phase: str = "main1"
    life_points: int = 4000
    hand: list[str] = dc_field(default_factory=list)
    field: list[str] = dc_field(default_factory=list)
    graveyard: list[str] = dc_field(default_factory=list)
    banished: list[str] = dc_field(default_factory=list)
    extra_deck: list[str] = dc_field(default_factory=list)
    deck_count: int = 20
    skills: list[str] = dc_field(default_factory=list)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "State":
        known = {f for f in cls.__dataclass_fields__}
        return cls(**{k: v for k, v in data.items() if k in known})

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class Step:
    state: State
    action: str
    note: str = ""

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Step":
        return cls(
            state=State.from_dict(data.get("state", {})),
            action=str(data["action"]),
            note=str(data.get("note", "")),
        )

    def to_dict(self) -> dict[str, Any]:
        return {"state": self.state.to_dict(), "action": self.action, "note": self.note}


@dataclass
class ComboDemo:
    id: str
    archetype: str = "HERO"
    source: str = "synthetic"
    result: str = "unknown"  # win / loss / unknown
    deck: list[str] = dc_field(default_factory=list)
    tags: list[str] = dc_field(default_factory=list)
    steps: list[Step] = dc_field(default_factory=list)
    metadata: dict[str, Any] = dc_field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "ComboDemo":
        return cls(
            id=str(data["id"]),
            archetype=str(data.get("archetype", "HERO")),
            source=str(data.get("source", "unknown")),
            result=str(data.get("result", "unknown")),
            deck=list(data.get("deck", [])),
            tags=list(data.get("tags", [])),
            steps=[Step.from_dict(step) for step in data.get("steps", [])],
            metadata=dict(data.get("metadata", {})),
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "archetype": self.archetype,
            "source": self.source,
            "result": self.result,
            "deck": self.deck,
            "tags": self.tags,
            "steps": [step.to_dict() for step in self.steps],
            "metadata": self.metadata,
        }

    def validate(self) -> None:
        if not self.id:
            raise ValueError("ComboDemo.id must not be empty")
        if not self.steps:
            raise ValueError(f"{self.id}: steps must not be empty")
        for i, step in enumerate(self.steps):
            if not step.action:
                raise ValueError(f"{self.id}: step {i} has empty action")
        if self.result not in {"win", "loss", "unknown"}:
            raise ValueError(f"{self.id}: result must be win/loss/unknown")


def result_to_value(result: str) -> Optional[float]:
    if result == "win":
        return 1.0
    if result == "loss":
        return 0.0
    return None

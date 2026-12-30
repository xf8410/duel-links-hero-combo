"""A dependency-free behavioural-cloning baseline.

This is deliberately a small n-gram/backoff policy, not a claim of a strong
duel AI. It predicts the next action from the current public state and the
previous action, and is useful as a reproducible baseline before adding a
neural sequence model or real replay data.
"""
from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass, field
from typing import Iterable

from .schema import ComboDemo, State


def _cards(cards: Iterable[str]) -> tuple[str, ...]:
    return tuple(sorted(c.strip().lower() for c in cards if c.strip()))


def state_key(state: State, last_action: str = "") -> tuple:
    """Public-information context key; no hidden deck order is used."""
    return (
        state.phase,
        state.deck_count,
        _cards(state.hand),
        _cards(state.field),
        _cards(state.graveyard),
        last_action,
    )


def _backoff_keys(state: State, last_action: str = "") -> list[tuple]:
    """Most specific -> least specific contexts."""
    phase, deck_count, hand, field, grave, last = state_key(state, last_action)
    return [
        (phase, deck_count, hand, field, grave, last),
        (phase, hand, field, last),
        (phase, hand, last),
        (phase, last),
        (phase,),
        (),
    ]


@dataclass
class BackoffPolicy:
    """Predicts P(action | state) with simple count backoff."""

    counts: dict[tuple, Counter] = field(default_factory=lambda: defaultdict(Counter))
    action_counts: Counter = field(default_factory=Counter)

    def fit(self, demos: Iterable[ComboDemo]) -> "BackoffPolicy":
        for demo in demos:
            last = ""
            for step in demo.steps:
                for key in _backoff_keys(step.state, last):
                    self.counts[key][step.action] += 1
                self.action_counts[step.action] += 1
                last = step.action
        return self

    def predict_proba(self, state: State, last_action: str = "") -> Counter:
        for key in _backoff_keys(state, last_action):
            if key in self.counts and self.counts[key]:
                return self.counts[key]
        return self.action_counts

    def predict(self, state: State, last_action: str = "") -> str:
        scores = self.predict_proba(state, last_action)
        if not scores:
            return "unknown"
        # Stable tie-break, deterministic across runs.
        return sorted(scores.items(), key=lambda kv: (-kv[1], kv[0]))[0][0]

    def top_k(self, state: State, last_action: str = "", k: int = 3) -> list[str]:
        scores = self.predict_proba(state, last_action)
        return [a for a, _ in sorted(scores.items(), key=lambda kv: (-kv[1], kv[0]))[:k]]

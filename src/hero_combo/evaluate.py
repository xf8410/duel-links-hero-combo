"""Evaluation helpers for next-action prediction."""
from __future__ import annotations

from dataclasses import dataclass

from .model import BackoffPolicy
from .schema import ComboDemo


@dataclass
class EvalResult:
    examples: int
    top1_correct: int
    top3_correct: int

    @property
    def top1_accuracy(self) -> float:
        return self.top1_correct / self.examples if self.examples else 0.0

    @property
    def top3_accuracy(self) -> float:
        return self.top3_correct / self.examples if self.examples else 0.0

    def to_dict(self) -> dict:
        return {
            "examples": self.examples,
            "top1_correct": self.top1_correct,
            "top3_correct": self.top3_correct,
            "top1_accuracy": round(self.top1_accuracy, 4),
            "top3_accuracy": round(self.top3_accuracy, 4),
        }


def evaluate_topk(policy: BackoffPolicy, demos: list[ComboDemo]) -> EvalResult:
    examples = top1 = top3 = 0
    for demo in demos:
        last = ""
        for step in demo.steps:
            examples += 1
            preds = policy.top_k(step.state, last, k=3)
            top1 += int(bool(preds) and preds[0] == step.action)
            top3 += int(step.action in preds)
            last = step.action
    return EvalResult(examples=examples, top1_correct=top1, top3_correct=top3)

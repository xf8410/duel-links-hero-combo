"""CLI: train and evaluate the backoff combo policy on a JSONL dataset."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from .dataset import load_jsonl, train_val_split
from .evaluate import evaluate_topk
from .model import BackoffPolicy


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", required=True, help="Path to combo JSONL")
    parser.add_argument("--val-percent", type=int, default=20)
    parser.add_argument("--out", help="Write metrics JSON here")
    args = parser.parse_args()

    demos = load_jsonl(args.data)
    train, val = train_val_split(demos, args.val_percent)
    if not train:
        # Tiny datasets should still train rather than silently produce 0 examples.
        train, val = demos, []
    policy = BackoffPolicy().fit(train)
    result = evaluate_topk(policy, val if val else train)
    payload = {
        "train_demos": len(train),
        "val_demos": len(val),
        "train_steps": sum(len(d.steps) for d in train),
        "metrics": result.to_dict(),
        "note": "Baseline metrics on synthetic/small data; not a game-strength claim.",
    }
    text = json.dumps(payload, ensure_ascii=False, indent=2)
    print(text)
    if args.out:
        out = Path(args.out)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(text + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

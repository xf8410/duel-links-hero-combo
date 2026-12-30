import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from hero_combo import BackoffPolicy, evaluate_topk, load_jsonl, train_val_split  # noqa: E402


class PipelineTest(unittest.TestCase):
    def setUp(self) -> None:
        self.demos = load_jsonl(ROOT / "data" / "hero_sample.jsonl")

    def test_sample_dataset_loads_and_validates(self) -> None:
        self.assertGreaterEqual(len(self.demos), 4)
        for demo in self.demos:
            self.assertEqual(demo.archetype, "HERO")
            self.assertTrue(demo.steps)
            self.assertTrue(all(step.action for step in demo.steps))

    def test_split_is_deterministic_and_disjoint(self) -> None:
        train1, val1 = train_val_split(self.demos, 30)
        train2, val2 = train_val_split(self.demos, 30)
        self.assertEqual([d.id for d in train1], [d.id for d in train2])
        self.assertEqual([d.id for d in val1], [d.id for d in val2])
        self.assertFalse({d.id for d in train1} & {d.id for d in val1})

    def test_policy_trains_and_evaluates(self) -> None:
        policy = BackoffPolicy().fit(self.demos)
        result = evaluate_topk(policy, self.demos)
        self.assertGreater(result.examples, 0)
        self.assertGreaterEqual(result.top1_accuracy, 0.5)

    def test_cli_writes_metrics(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "metrics.json"
            subprocess.run(
                [sys.executable, "-m", "hero_combo.train", "--data", str(ROOT / "data" / "hero_sample.jsonl"), "--out", str(out)],
                cwd=ROOT,
                env={**__import__("os").environ, "PYTHONPATH": str(ROOT / "src")},
                check=True,
                capture_output=True,
                text=True,
            )
            payload = json.loads(out.read_text(encoding="utf-8"))
            self.assertIn("metrics", payload)
            self.assertIn("top1_accuracy", payload["metrics"])


if __name__ == "__main__":
    unittest.main()

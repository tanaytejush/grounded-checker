import io
import json
from collections import Counter
from contextlib import redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from evals import run
from evals.judge import Judge, parse_reply


GOOD = '{"label":"supported","reason":"Same claim."}'


def dataset():
    return [json.loads(line) for line in run.DATA.read_text(encoding="utf-8").splitlines()]


class DatasetTests(TestCase):
    def test_balance_and_review_table(self):
        cases = dataset()
        self.assertEqual(len(cases), 50)
        self.assertEqual(len({c["id"] for c in cases}), 50)
        self.assertEqual(len({c["source"] for c in cases}), 50)
        self.assertEqual(Counter(c["label"] for c in cases), {"supported": 25, "unsupported": 25})
        self.assertEqual(Counter(c["split"] for c in cases), {"dev": 15, "test": 35})
        for split in ("dev", "test"):
            subset = [c for c in cases if c["split"] == split]
            self.assertEqual({c["error_type"] for c in subset}, {
                "wrong_number", "wrong_unit", "negation", "invented_fact", "partly_correct", "paraphrase"
            })
        review = run.DATA.with_name("REVIEW.md").read_text(encoding="utf-8")
        for case in cases:
            fields = ["id", "split", "source", "answer", "label", "error_type"]
            self.assertIn("| " + " | ".join(case[k] for k in fields) + " |", review)


class JudgeTests(TestCase):
    def test_strict_schema(self):
        self.assertEqual(parse_reply(GOOD)["label"], "supported")
        for bad in ("[]", "prefix " + GOOD, "{}", GOOD.replace("supported", "maybe"),
                    GOOD.replace("Same claim.", " "), GOOD.replace("Same claim.", "a" * 241),
                    GOOD[:-1] + ', "reason":"again"}', GOOD[:-1] + ', "extra":1}'):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                parse_reply(bad)

    @patch.dict("os.environ", {"JUDGE_MODEL": "fake-model", "JUDGE_API_KEY": "dummy",
                               "JUDGE_BASE_URL": "https://example.invalid/v1/"})
    @patch("evals.judge.HTTPSConnection")
    def test_wire_format_and_no_gold_fields(self, client):
        conn = client.return_value
        response = conn.getresponse.return_value
        response.status = 200
        response.read.return_value = json.dumps({"choices": [{"message": {"content": GOOD}}]})
        self.assertEqual(Judge()("S", "A")["label"], "supported")
        client.assert_called_once_with("example.invalid", None, timeout=90)
        method, path, raw, headers = conn.request.call_args.args
        self.assertEqual((method, path), ("POST", "/v1/chat/completions"))
        self.assertEqual(headers["Authorization"], "Bearer dummy")
        body = json.loads(raw)
        self.assertEqual(body["model"], "fake-model")
        self.assertEqual(json.loads(body["messages"][1]["content"]), {"source": "S", "answer": "A"})
        conn.close.assert_called_once()

    @patch("evals.judge.time.sleep")
    def test_recovered_failures_are_counted(self, sleep):
        with patch.object(Judge, "request", side_effect=[TimeoutError(), "bad", GOOD]):
            report = run.evaluate(dataset()[:1], Judge())
        self.assertEqual(report["metrics"]["failed_calls"], 2)
        self.assertEqual(report["metrics"]["failed_examples"], 0)
        self.assertEqual(report["failures"][0]["failed_calls"], ["TimeoutError", "JSONDecodeError"])
        self.assertEqual(sleep.call_count, 2)

    @patch("evals.judge.time.sleep")
    def test_no_predictions_no_scores(self, sleep):
        with patch.object(Judge, "request", side_effect=TimeoutError("private details")):
            report = run.evaluate(dataset()[:1], Judge())
        self.assertEqual(report["metrics"]["failed_calls"], 3)
        self.assertEqual(report["metrics"]["failed_examples"], 1)
        self.assertIsNone(report["metrics"]["accuracy"])
        self.assertNotIn("private details", json.dumps(report))


class EvaluationTests(TestCase):
    def test_unsupported_is_positive(self):
        pos, neg = "unsupported", "supported"
        pairs = [(pos, pos), (pos, neg), (pos, neg), (neg, pos), (neg, neg), (neg, None)]
        scores = run.metrics([{"label": a, "prediction": b, "failed_calls": []} for a, b in pairs])
        self.assertEqual(scores["accuracy"], 2 / 5)
        self.assertEqual(scores["precision"], 1 / 2)
        self.assertEqual(scores["recall"], 1 / 3)
        self.assertEqual(scores["f1"], 2 / 5)
        self.assertEqual(scores["failed_examples"], 1)

    @patch("evals.judge.time.sleep")
    def test_runner_with_fake_llm(self, sleep):
        with TemporaryDirectory() as tmp, patch.object(run, "ROOT", Path(tmp)), redirect_stdout(io.StringIO()):
            with patch.object(Judge, "request", side_effect=[TimeoutError()] * 3 + [GOOD] * 14):
                self.assertEqual(run.main(["--split", "dev"]), 1)
            path = Path(tmp) / "results" / "dev" / "comparison.json"
            report = json.loads(path.read_text(encoding="utf-8"))
            judge = report["judge"]
            self.assertEqual(judge["status"], "incomplete")
            self.assertEqual(judge["metrics"]["scored"], 14)
            self.assertEqual(judge["by_error_type"]["paraphrase"]["failed_examples"], 1)
            self.assertEqual(len(judge["wrong_answers"]), 7)
            self.assertTrue(all(r["split"] == "dev" for r in judge["predictions"]))
            with patch.object(Judge, "request", return_value=GOOD) as fake:
                self.assertEqual(run.main([]), 0)
                self.assertEqual(fake.call_count, 35)
                self.assertEqual(run.main(["--rules-only"]), 0)
                self.assertEqual(fake.call_count, 35)
            saved = Path(tmp) / "results" / "test"
            self.assertTrue((saved / "comparison.json").exists())
            self.assertTrue((saved / "rules.json").exists())

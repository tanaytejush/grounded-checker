"""Run both checkers on one split and save comparable, auditable scores."""

import argparse
from collections import Counter
import json
from pathlib import Path

from checker.core import check
from .judge import Judge

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "eval_set.jsonl"
POS = "unsupported"


def rules(source, answer):
    result = check(source, answer)
    label = "supported" if result["summary"]["overall"] == "GROUNDED" else POS
    return {"label": label, "reason": " ".join(c["reason"] for c in result["claims"]),
            "failed_calls": []}


def metrics(rows):
    valid = [r for r in rows if r["prediction"] is not None]
    counts = Counter((r["label"] == POS, r["prediction"] == POS) for r in valid)
    tp, tn = counts[True, True], counts[False, False]
    fp, fn = counts[False, True], counts[True, False]
    return {
        "total": len(rows), "scored": len(valid), "failed_examples": len(rows) - len(valid),
        "failed_calls": sum(len(r["failed_calls"]) for r in rows),
        "tp": tp, "tn": tn, "fp": fp, "fn": fn,
        "accuracy": (tp + tn) / len(valid) if valid else None,
        "precision": tp / (tp + fp) if tp + fp else None,
        "recall": tp / (tp + fn) if tp + fn else None,
        "f1": 2 * tp / (2 * tp + fp + fn) if tp + fp + fn else None,
    }


def evaluate(cases, predict):
    rows = []
    for case in cases:
        result = predict(case["source"], case["answer"])
        rows.append({**case, "prediction": result["label"], "reason": result["reason"],
                     "failed_calls": result["failed_calls"]})
    totals = metrics(rows)
    status = "complete" if totals["scored"] == len(rows) else "incomplete"
    if not totals["scored"]:
        status = "not run yet"
    return {
        "status": status, "metrics": totals,
        "by_error_type": {
            kind: metrics([r for r in rows if r["error_type"] == kind])
            for kind in sorted({r["error_type"] for r in rows})
        },
        "wrong_answers": [r for r in rows if r["prediction"] and r["prediction"] != r["label"]],
        "failures": [r for r in rows if r["failed_calls"]],
        "predictions": rows,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--split", choices=["dev", "test"], default="test")
    parser.add_argument("--rules-only", action="store_true", help="Skip the model entirely")
    args = parser.parse_args(argv)
    cases = [json.loads(line) for line in DATA.read_text(encoding="utf-8").splitlines()]
    cases = [c for c in cases if c["split"] == args.split]
    if not cases:
        parser.error("Empty split")
    out = ROOT / "results" / args.split
    out.mkdir(parents=True, exist_ok=True)
    report = {"split": args.split, "positive": POS, "rules": evaluate(cases, rules),
              "judge": {"status": "not run yet"}}
    if not args.rules_only:
        judge = Judge()
        report["judge"] = {"model": judge.model, **evaluate(cases, judge)}
    path = out / ("rules.json" if args.rules_only else "comparison.json")
    path.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    for name in ("rules", "judge"):
        entry = report[name]
        print(name, entry["status"], json.dumps(entry.get("metrics")))
    print(path)
    return int(not args.rules_only and report["judge"]["status"] != "complete")


if __name__ == "__main__":
    raise SystemExit(main())

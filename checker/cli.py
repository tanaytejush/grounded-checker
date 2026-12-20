"""Command line interface for checking UTF-8 text files."""

import argparse
import json
from pathlib import Path

from .core import check

CASES = Path(__file__).resolve().parent.parent / "cases"


def table(result: dict) -> str:
    """Align the four display columns without truncating evidence."""
    rows = [("Claim", "Verdict", "Score", "Evidence")]
    for item in result["claims"]:
        rows.append((item["claim"], item["verdict"], f'{item["score"]:.2f}',
                     item["evidence"] or "-"))
    widths = [max(map(len, column)) for column in zip(*rows)]
    lines = [" | ".join(cell.ljust(w) for cell, w in zip(row, widths)).rstrip()
             for row in rows]
    lines.insert(1, "-+-".join("-" * w for w in widths))
    lines.append("Overall: " + result["summary"]["overall"])
    for fact in result["missing_required_facts"]:
        lines.append("Missing: " + fact)
    return "\n".join(lines)


def main() -> None:
    """Parse a file pair or check every bundled answer in filename order."""
    parser = argparse.ArgumentParser(description="Check answer claims against a policy.")
    parser.add_argument("policy", type=Path, nargs="?")
    parser.add_argument("answer", type=Path, nargs="?")
    parser.add_argument("--demo", action="store_true", help="run all bundled answers")
    parser.add_argument("--json", action="store_true", help="print structured results")
    parser.add_argument("--required", action="append", metavar="FACT", help="repeat for each fact")
    args = parser.parse_args()
    if args.demo:
        if args.policy or args.answer:
            parser.error("--demo uses its own policy and answers")
        policy = CASES / "policy.txt"
        answers = sorted(CASES.glob("answer_*.txt"))
        if not answers:
            parser.error("No demo answers found in cases/")
    else:
        if not args.policy or not args.answer:
            parser.error("provide POLICY and ANSWER files or use --demo")
        policy, answers = args.policy, [args.answer]

    try:
        reference = policy.read_text(encoding="utf-8-sig")
        results = {path.name: check(reference, path.read_text(encoding="utf-8-sig"),
                                    args.required) for path in answers}
    except FileNotFoundError as exc:
        parser.error(f"File not found: {exc.filename}")
    except (OSError, UnicodeError) as exc:
        parser.error(f"Cannot read UTF-8 input: {exc}")

    if args.json:
        print(json.dumps(results if args.demo else results[args.answer.name], indent=2))
    elif args.demo:
        print("\n\n".join(f"{name}\n{table(result)}" for name, result in results.items()))
    else:
        print(table(results[args.answer.name]))

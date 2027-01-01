"""Run with pytest or, offline, unittest discovery."""

import json
from pathlib import Path
import subprocess
import sys
from unittest import TestCase

from checker.core import check, extract_numbers, normalize, split_claims

ROOT = Path(__file__).resolve().parents[1]
CASES = ROOT / "cases"
POLICY = (CASES / "policy.txt").read_text(encoding="utf-8")


def example(name):
    return check(POLICY, (CASES / f"answer_{name}.txt").read_text(encoding="utf-8"))


class CheckerTests(TestCase):
    def test_supported(self):
        result = example("supported")
        assert result["summary"]["overall"] == "GROUNDED"
        assert result["summary"]["SUPPORTED"] == len(result["claims"]) == 4

    def test_unsupported(self):
        result = example("unsupported")
        assert result["summary"]["NOT_SUPPORTED"] > len(result["claims"]) / 2

    def test_partial(self):
        result = example("partial")
        assert [c["verdict"] for c in result["claims"]] == [
            "SUPPORTED", "PARTIALLY_SUPPORTED", "NOT_SUPPORTED"
        ]
        assert result["claims"][1]["score"] == 0.6
        assert result["summary"]["overall"] == "NOT_FULLY_GROUNDED"

    def test_contradictions(self):
        claims = example("contradicts")["claims"]
        assert len(claims) == 3
        assert all(c["verdict"] == "CONTRADICTED" for c in claims)
        assert "7 days" in claims[0]["evidence"]

    def test_offtopic(self):
        assert example("offtopic")["summary"]["NOT_SUPPORTED"] == 3

    def test_split(self):
        assert split_claims("Rs. 500 is due! Wait 7.5 hours.\n\nReady?\nYes") == [
            "Rs. 500 is due!", "Wait 7.5 hours.", "Ready?", "Yes"
        ]

    def test_money(self):
        for text in ("₹500", "Rs. 500", "500 rupees", "INR 500.00"):
            assert extract_numbers(text) == {"500 INR"}

    def test_units(self):
        assert extract_numbers("seven days") == extract_numbers("7 days") == {"7 days"}
        assert extract_numbers("$10, 7.5 hours and five percent") == {
            "10 USD", "7.5 hours", "5 %"
        }

    def test_negative_quantity_is_distinct(self):
        for sign in ("-", "\u2212"):
            source = f"The freezer target is {sign}18 degrees."
            assert extract_numbers(source) == {"-18"}
            assert check(source, "The freezer target is 18 degrees.")["summary"]["overall"] == "NOT_FULLY_GROUNDED"
            assert check(source, source)["summary"]["overall"] == "GROUNDED"

    def test_stems(self):
        assert normalize("The refunds refunded REFUNDING") == ["refund"] * 3

    def test_missing(self):
        result = check(POLICY, "Request a refund. Within seven days.",
                       ["refund within 7 days", "original payment method"])
        assert result["missing_required_facts"] == ["original payment method"]

    def test_new_amount(self):
        claim = "We charge a return fee of $50."
        assert check("We charge a return fee.", claim)["claims"][0]["verdict"] == "NOT_SUPPORTED"

    def test_negation(self):
        for negative in ("cannot", "won't", "never", "do not"):
            result = check(f"We {negative} accept returns.", "We accept returns.")
            assert result["claims"][0]["verdict"] == "CONTRADICTED"

    def test_tie_uses_first_sentence(self):
        item = check("Refunds take time. Refunds cost money.", "Refunds.")["claims"][0]
        assert item["evidence"] == "Refunds take time."

    def test_empty_inputs(self):
        assert check(POLICY, "")["summary"]["overall"] == "NOT_FULLY_GROUNDED"
        assert check("", "Free pickup.")["claims"][0]["evidence"] is None

    def test_cli_json(self):
        output = subprocess.check_output([
            sys.executable, "check.py", "cases/policy.txt", "cases/answer_partial.txt",
            "--json", "--required", "invoice", "--required", "warehouse inspection"
        ], cwd=ROOT)
        assert json.loads(output)["missing_required_facts"] == ["warehouse inspection"]

    def test_missing_file(self):
        proc = subprocess.run([sys.executable, "check.py", "absent.txt", "cases/policy.txt"],
                              cwd=ROOT, capture_output=True, text=True)
        assert proc.returncode == 2
        assert "File not found: absent.txt" in proc.stderr

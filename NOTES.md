# Author notes

## Why these choices

A support reviewer needs to see which policy line led to a decision. Using one sentence keeps that link easy to inspect. It also means a claim that depends on several policy lines can be underrated. The checker has no model, network dependency, training step or random behavior. The same input produces the same result.

The CLI handles files and formatting. All decisions live in `checker/core.py`, so another program can call `check(reference, answer, required_facts)` directly. The thin wrapper keeps the demo command short. The tests use standard TestCase methods that pytest discovers, so the same suite can run offline with unittest.

## Follow one answer through the code

1. `check.py` calls `main()`. It reads UTF-8 with optional BOM, accepts repeated facts and sorts demo filenames for predictable output. A missing file becomes an argparse error with the path.
2. `check()` calls `split_claims()` on the policy and answer. It keeps punctuation for readable evidence. Decimal points and the period before a rupee amount stay inside the sentence. Blank lines and punctuation alone create no claims.
3. `normalize()` removes negation for matching and keeps the original text for a separate polarity check. This lets “Electronics can be returned” find “Electronics cannot be returned.” It standardizes quantities with `_quantity()`, lowercases, drops common words and uses `_stem()` to trim one ending. A small suffix list is transparent but misses irregular forms. Removing words like “before” and “after” also loses timing distinctions.
4. `_coverage()` uses sets so repeating a word cannot inflate its weight. The claim is the denominator because the policy can include extra context. Policy tokens are computed once per call. Each claim scans every policy sentence, keeping the first best positive match. Empty content scores zero. This is a simple exhaustive search for short policies.
5. `_verdict()` rejects weak matches first. Otherwise `extract_numbers()` compares whole quantities. Decimal formatting avoids floating-point differences and treats 500.00 as 500. Unit labels distinguish currencies, percentages, hours and days. A missing value for a unit already present is a conflict. A negation mismatch also takes priority over a generic missing amount. A new unit or missing bare number is unsupported. A sentence with several amounts in the same unit can confuse this rule because it cannot link amounts to their roles.
6. `check()` records one reason and rounds only the displayed score. It counts every verdict, including zeros. An empty answer is treated as incomplete to avoid approving silence. Required facts use the union of all answer tokens. Less than half present means mostly absent. This is a reminder for the reviewer, independent of claim accuracy.
7. `table()` sizes columns from their contents. JSON preserves the reasons, counts and missing facts. Demo JSON groups results by filename.

## Threshold review

I kept the suggested 0.35 and 0.70 after reviewing all five demo answers. Off-topic claims scored at most 0.20. The signed declaration claim shared three of five tokens (include, invoice, return), so 0.60 gave partial support. The supported examples scored 1.00. A changed deadline still scored 0.80, which shows why a number check is necessary. These examples are smoke tests, not a statistical calibration. I would tune on separate labeled examples and track false approvals before deploying.

## Five interview questions

1. **Why use claim coverage instead of Jaccard similarity?** A long policy sentence can fully support a short claim. Jaccard would penalize extra policy words.
2. **How can a perfect score contradict the policy?** The score measures shared content words. Negation is evaluated independently and can reverse the result.
3. **What happens when two sentences tie?** The first positive match wins. This is reproducible but may miss a later exception.
4. **Can an answer be grounded but incomplete?** Yes. A correct refund deadline may omit the payment method. Required facts flag that separately.
5. **How would you improve reliability?** Label difficult paraphrases, exceptions and reversed roles. Compare this baseline with atomic claim splitting and a local entailment model, measuring false approvals and missed support separately.

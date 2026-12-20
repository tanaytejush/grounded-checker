# Grounded or not?

## What it does

Check a customer support answer against a written policy, one sentence at a time.
Each claim gets a verdict, a word coverage score, an evidence sentence when available and a short reason in JSON.
The checker runs offline with Python 3.10+ and the standard library.

## Run it in one command

From the project folder, run `python check.py --demo`. Only the tests use pytest.

For a fresh PowerShell environment, create the venv once and use its interpreter directly.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe check.py --demo
.\.venv\Scripts\python.exe -m pytest -q
```

With the venv active, use `python -m pytest -q`. If pip is offline, the same tests also run with `python -m unittest discover -s tests -q`.

Check any pair of UTF-8 text files. Repeat `--required` to check for omissions.

```powershell
python check.py cases/policy.txt cases/answer_partial.txt
python check.py cases/policy.txt cases/answer_partial.txt --json --required "invoice" --required "original payment method"
```

## Example output

The partial case produces this table.

```text
Claim                                                          | Verdict             | Score | Evidence
---------------------------------------------------------------+---------------------+-------+----------------------------------------------------
You can request a refund within 7 days of delivery.            | SUPPORTED           | 1.00  | You may request a refund within 7 days of delivery.
Include the invoice and a signed declaration with your return. | PARTIALLY_SUPPORTED | 0.60  | Include the invoice with your return.
We offer free doorstep pickup.                                 | NOT_SUPPORTED       | 0.00  | -
Overall: NOT_FULLY_GROUNDED
```

## How it works

1. Split both inputs at sentence boundaries and newlines, preserving amounts like Rs. 500 and decimals like 7.5.
2. Lowercase words, remove common filler words and trim simple endings. Convert number words from one to ten and standardize units. For example, ₹500 and 500 rupees both become `500 INR`.
3. Divide the number of distinct claim tokens shared with a policy sentence by the number of distinct claim tokens. Use the highest score, taking the first sentence on ties. Zero overlap yields no evidence.
4. Apply the rules below in order, using the unrounded score. Negation is checked separately, so even a score of 1.00 can accompany a contradiction.

## Verdict meanings

| First matching condition | Verdict |
| --- | --- |
| Coverage below 0.35 | NOT_SUPPORTED |
| A different value for the same unit, or negation on just one side | CONTRADICTED |
| Another claim quantity is absent from the evidence | NOT_SUPPORTED |
| Coverage at least 0.70 | SUPPORTED |
| Remaining cases | PARTIALLY_SUPPORTED |

A nonempty answer is GROUNDED only when every claim is SUPPORTED. Otherwise it is NOT_FULLY_GROUNDED.
Required facts are a separate completeness check. A fact is listed as missing when less than half its distinct content tokens appear anywhere in the answer. This check ignores empty facts and does not change the overall verdict.

## Where it gets things wrong

- A paraphrase like “send it back” may have little overlap with “return the item.”
- Reversing who pays a fee can preserve every word and pass the check.
- A negation anywhere in a sentence affects the entire sentence. Double negatives and exceptions can confuse it.
- Two facts joined in one sentence get a single verdict and a single piece of evidence.
- A required fact's words may occur across unrelated sentences. The omission check cannot prove the fact was stated correctly.

## One thing I'd change

I would split compound sentences into atomic facts and evaluate a small local entailment (NLI) model in place of word overlap. I'd keep explicit amount checks and compare errors on a separate set of labeled answers.

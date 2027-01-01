# Grounded or not?

## What it does

Check a customer support answer against a written policy, one sentence at a time.
Each claim gets a verdict, a word coverage score, an evidence sentence when available and a short reason in JSON.
The checker runs offline with Python 3.10+ and the standard library.

See the [evaluation](#compare-the-rules-with-an-llm-judge) for the labeled dataset, measured scores and optional local judge.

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

## Compare the rules with an LLM judge

The [50 examples](data/eval_set.jsonl) are original, AI-drafted source and answer pairs. The repository owner has not reviewed the labels yet. Use the [review table](data/REVIEW.md) to check every pair. A supported answer can omit details, but every claim must follow from its source. One unsupported detail makes the entire answer unsupported.

There are 25 examples per label. The dev split has 8 supported and 7 unsupported examples. The test split has 17 supported and 18 unsupported examples. Use only dev for tuning. No thresholds or prompts were tuned for this run. The baseline includes a fix for numeric signs found before evaluation.

### Test results

**The rules classified 22 of 35 answers correctly.** They accepted 7 unsupported answers and rejected 6 supported ones. The [saved report](results/test/rules.json) includes the individual predictions and all 13 mistakes. No local Ollama model was available for this run.

| Checker | Accuracy | Precision | Recall | F1 | Scored | Failed calls |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Rules | 62.86% | 64.71% | 61.11% | 62.86% | 35/35 | 0 |
| LLM judge | not run yet | not run yet | not run yet | not run yet | not run yet | not run yet |

The positive label is **unsupported**. Precision measures how often a flagged answer was unsupported. Recall measures how many unsupported answers were caught. F1 is their harmonic mean. The rules map only GROUNDED to supported.

| Test category | Rules correct | LLM correct |
| --- | ---: | ---: |
| Correct paraphrase | 11/17 | not run yet |
| Wrong number | 2/3 | not run yet |
| Wrong unit | 0/4 | not run yet |
| Negation | 4/4 | not run yet |
| Invented fact | 3/3 | not run yet |
| Partly correct | 2/4 | not run yet |

The rules missed every unit substitution in this small sample. For example, they accepted 300 feet for 300 meters. Each category has few examples, the topics are synthetic, and the labels still need review. These scores cannot establish performance on real customer traffic or which checker is better.

### Run the evaluation

Python 3.10+ is enough for the runner. To reproduce the baseline without a model, run `python -m evals.run --rules-only`. For both checkers, install [Ollama for Windows](https://docs.ollama.com/windows) once if needed.

```powershell
winget install --id Ollama.Ollama -e
```

Open a fresh PowerShell in the repository with Ollama running. If the app isn't running, start `ollama serve` in a separate terminal.

```powershell
ollama pull qwen2.5:3b
python -m evals.run
Get-Content results/test/comparison.json
```

For development use `python -m evals.run --split dev`. Runs replace the corresponding file in `results/dev/` or `results/test/`. Rules-only runs write `rules.json`. Combined runs write `comparison.json`. Each contains overall and per-category metrics, predictions, wrong answers and failures. Only the test baseline is tracked. Run offline tests with `python -m unittest discover -s tests -v`.

The standard-library client uses the OpenAI-compatible chat completions endpoint. Defaults are `JUDGE_BASE_URL=http://127.0.0.1:11434/v1`, `JUDGE_MODEL=qwen2.5:3b` and no key. Set environment variables directly in your shell. [.env.example](.env.example) documents their names. Files are not loaded automatically. For a remote service use HTTPS and supply `JUDGE_API_KEY` through your environment. A remote run sends each source and answer to that provider and may incur charges.

The judge sees only the source and answer. It must return exactly `{"label":"supported","reason":"The source confirms the claim."}` or the same structure with an unsupported label and an appropriate reason. Reasons are limited to 240 characters. Each example gets at most three attempts with a 90-second socket timeout and waits of one and two seconds. Invalid JSON and timeouts count as failed calls even when a retry succeeds.

Exhausted examples have a null prediction. Metrics use valid predictions only, with null for undefined ratios. An incomplete run exits with code 1 and reports coverage. Compare final scores only when both checkers score all 35 test cases. Even at temperature zero, model versions and hardware can affect results.

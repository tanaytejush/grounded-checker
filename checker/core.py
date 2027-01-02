"""Deterministic, sentence-level checks against one policy."""

import re
from decimal import Decimal

LOW = 0.35
HIGH = 0.70
REQUIRED_COVERAGE = 0.50
VERDICTS = ("SUPPORTED", "PARTIALLY_SUPPORTED", "NOT_SUPPORTED", "CONTRADICTED")

STOP = set("""
a an the and or of in to on at by for from with within after before as it its
is are was were be been being can could may must should will would do does did
has have had we our you your they their this that these those i my us
not no never cannot
""".split())
NEGATION = re.compile(r"\b(?:not|no|never|cannot|\w+n['’]t)\b", re.I)
WORDS = {word: str(i) for i, word in enumerate(
    "one two three four five six seven eight nine ten".split(), 1
)}
VALUE = r"(?:\d+(?:,\d{3})*(?:\.\d+)?|" + "|".join(WORDS) + r")"
NUMBER = re.compile(
    rf"(?<!\w)(?:(?P<prefix>₹|\$|rs\.?|inr)\s*)?"
    rf"(?P<sign>[-\u2212]?)(?P<value>{VALUE})(?P<suffix>[ \t-]*(?:days?|hours?|rupees?|rs\.?|inr|percent|dollars?)\b|[ \t]*%)?"
    rf"(?!\w)", re.I
)


def split_claims(answer: str) -> list[str]:
    """Preserve sentence punctuation, including decimal points and Rs. amounts."""
    boundary = r"[\r\n]+|[!?]+|(?<!\bRs)\.(?!\d)|(?<=\bRs)\.(?![ \t]*\d)"
    claims = []
    start = 0
    for match in re.finditer(boundary, answer, re.I):
        piece = answer[start:match.end()].strip()
        if re.search(r"\w", piece):
            claims.append(piece)
        start = match.end()
    tail = answer[start:].strip()
    if re.search(r"\w", tail):
        claims.append(tail)
    return claims


def _quantity(match: re.Match[str]) -> str:
    """Canonicalize a quantity without floating-point rounding."""
    raw = match["value"].lower().replace(",", "")
    value = format(Decimal(WORDS.get(raw, raw)), "f")
    if "." in value:
        value = value.rstrip("0").rstrip(".")
    if match["sign"] and value != "0":
        value = "-" + value
    unit = (match["prefix"] or match["suffix"] or "").lower().strip(" \t-.")
    if unit in {"₹", "rs", "inr", "rupee", "rupees"}:
        unit = "INR"
    elif unit in {"$", "dollar", "dollars"}:
        unit = "USD"
    elif unit in {"%", "percent"}:
        unit = "%"
    elif unit:
        unit = unit.rstrip("s") + "s"
    return f"{value} {unit}".strip()


def extract_numbers(text: str) -> set[str]:
    """Return distinct values with units, for example '7 days' or '500 INR'."""
    return {_quantity(m) for m in NUMBER.finditer(text)}


def _stem(word: str) -> str:
    """Remove one common ending while keeping at least three letters."""
    if word.endswith(("sses", "xes", "ches", "shes", "zes")):
        return word[:-2]
    for ending in ("ing", "ed", "s"):
        if ending == "s" and word.endswith(("ss", "us", "is")):
            break
        if word.endswith(ending) and len(word) >= len(ending) + 3:
            return word[:-len(ending)]
    return word


def normalize(text: str) -> list[str]:
    """Tokenize quantities and words, leaving polarity to a separate check."""
    text = NEGATION.sub(" ", text)
    text = NUMBER.sub(lambda m: " " + _quantity(m) + " ", text)
    words = re.findall(r"\d+(?:\.\d+)?|[a-z]+|%", text.lower())
    return [_stem(w) for w in words if w not in STOP]


def _coverage(tokens: set[str], evidence: set[str]) -> float:
    """Measure the fraction of distinct claim tokens present in evidence."""
    return len(tokens & evidence) / len(tokens) if tokens else 0.0


def _verdict(claim: str, evidence: str, score: float) -> tuple[str, str]:
    """Check relevance first, then conflicts, missing quantities and support."""
    if score < LOW:
        return "NOT_SUPPORTED", "Too few claim words appear together in the policy."
    known = extract_numbers(evidence)
    missing = sorted(extract_numbers(claim) - known)
    units = {n.partition(" ")[2] for n in known} - {""}
    for number in missing:
        if number.partition(" ")[2] in units:
            return "CONTRADICTED", f"The policy gives a different value for {number}."
    if bool(NEGATION.search(claim)) != bool(NEGATION.search(evidence)):
        return "CONTRADICTED", "Only one sentence negates the rule."
    if missing:
        return "NOT_SUPPORTED", f"The evidence does not mention {missing[0]}."
    if score >= HIGH:
        return "SUPPORTED", "Strong word overlap with no detected conflict."
    return "PARTIALLY_SUPPORTED", "Only some claim words appear in the evidence."


def check(reference: str, answer: str, required_facts: list[str] | None = None) -> dict:
    """Check each claim independently and report omissions across the answer."""
    policy = [(s, set(normalize(s))) for s in split_claims(reference)]
    claims = []
    counts = dict.fromkeys(VERDICTS, 0)
    answer_tokens = set()
    for claim in split_claims(answer):
        tokens = set(normalize(claim))
        answer_tokens.update(tokens)
        score, evidence = 0.0, ""
        for sentence, words in policy:
            candidate = _coverage(tokens, words)
            if candidate > score:
                score, evidence = candidate, sentence
        verdict, reason = _verdict(claim, evidence, score)
        counts[verdict] += 1
        claims.append(dict(claim=claim, verdict=verdict, score=round(score, 2),
                           evidence=evidence or None, reason=reason))

    missing = []
    for fact in required_facts or []:
        words = set(normalize(fact))
        if words and _coverage(words, answer_tokens) < REQUIRED_COVERAGE:
            missing.append(fact)
    grounded = bool(claims) and counts["SUPPORTED"] == len(claims)
    return {
        "claims": claims,
        "summary": {**counts, "overall": "GROUNDED" if grounded else "NOT_FULLY_GROUNDED"},
        "missing_required_facts": missing,
    }

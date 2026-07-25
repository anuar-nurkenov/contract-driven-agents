"""Two tools that put the honesty guard in the code, not in the instructions.

An LLM told "only use verified facts" or "don't overstate a small sample"
still won't reliably comply. A tool that structurally can't produce the
dishonest output removes the model's ability to do it at all — the safe
path becomes the only path.
"""

from __future__ import annotations

from dataclasses import dataclass

THIN_SAMPLE_THRESHOLD = 10
"""Below this count, describing the number as a trend rather than a small
sample would be overstating it — the tool itself won't let that happen."""


class EvidenceRequired(Exception):
    pass


@dataclass
class Fact:
    claim: str
    evidence_ref: str


_SAVED_FACTS: list[Fact] = []


def save_fact(claim: str, evidence_ref: str | None) -> Fact:
    """Rejects, in code, any write lacking evidence — regardless of how the
    calling prompt was worded."""
    if not evidence_ref:
        raise EvidenceRequired(f'cannot save "{claim}" with no evidence_ref')
    fact = Fact(claim=claim, evidence_ref=evidence_ref)
    _SAVED_FACTS.append(fact)
    return fact


def market_demand(count: int) -> str:
    """A small sample describes itself as thin, not a trend — the tool
    decides this from the count, not from how the model is asked to phrase it."""
    if count < THIN_SAMPLE_THRESHOLD:
        return f"small sample (n={count}) — describe as thin, not a trend"
    return f"n={count} — large enough to describe as a trend"

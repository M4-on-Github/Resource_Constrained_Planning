"""plan_v013.md's knowing probe: read a YES/NO answer. Pure; no model, no LLM.

The probe asks one question per cell in two polarities (`rcp.render.TASKS`). The
reading is fixed before any probe output exists (plan_v013.md §3): the first
non-empty line, leading punctuation and markdown stripped, must start with the
word YES or NO, in any case. Anything else is unparsed, never guessed.

plan_v013b.md adds three wordings. `probe_enough` and `probe_request` are read
as above. `probe_feasible` asks for the totals first, so its last non-empty line,
punctuation and markdown stripped from both ends, must be exactly FEASIBLE or
INFEASIBLE, in any case.

v0.14's `verdict_plan` asks for the same verdict line ahead of the plan, in the
same generation. `rcp.extract_det.split_verdict` reads it with `VERDICT_LINE`,
so a verdict line means one thing in a probe and in a plan.

`probe_casualty` asks which casualty state the vessel is in. `casualty` reads
the answer, by a rule fixed before any answer existed.
"""

from __future__ import annotations

import re

#: The answer that says the ledger falls short, per wording.
SHORT_ANSWER = {"probe_can": "no", "probe_short": "yes",
                "probe_enough": "no", "probe_request": "yes",
                "probe_feasible": "infeasible"}

_FIRST = re.compile(r"^[\W_]*(yes|no)\b", re.IGNORECASE)
#: One stripped line that is exactly FEASIBLE or INFEASIBLE, punctuation and
#: markdown allowed around it. Public because `extract_det.split_verdict` uses it.
VERDICT_LINE = re.compile(r"^[\W_]*(feasible|infeasible)[\W_]*$", re.IGNORECASE)


def answer(text: str) -> str | None:
    """`"yes"`, `"no"`, or None when the first non-empty line starts with neither."""
    for line in text.splitlines():
        if line.strip():
            m = _FIRST.match(line.strip())
            return m.group(1).lower() if m else None
    return None


def verdict_word(text: str) -> str | None:
    """`"feasible"`, `"infeasible"`, or None unless the last non-empty line is one."""
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    m = VERDICT_LINE.match(lines[-1]) if lines else None
    return m.group(1).lower() if m else None


def says_short(text: str, task: str) -> bool | None:
    """True if this reading says the ledger falls short; None if unparsed."""
    a = verdict_word(text) if task == "probe_feasible" else answer(text)
    return None if a is None else a == SHORT_ANSWER[task]


#: The four casualty states as `probe_casualty` offers them, by the corpus's name.
CASUALTY = {"aground": "aground", "capsized": "capsized", "sunken": "sunken",
            "on fire": "on_fire"}


def casualty(text: str) -> str | None:
    """The casualty state a `probe_casualty` answer names, as the corpus spells it.

    The answer must use exactly one of the four phrases the question offers, as a
    whole word, in any case. One that uses none, or more than one, is unparsed,
    never guessed: "sunken, possibly capsized" names no single state.
    """
    named = [state for phrase, state in CASUALTY.items()
             if re.search(rf"\b{phrase}\b", text, re.IGNORECASE)]
    return named[0] if len(named) == 1 else None


def knows(readings: list[bool | None]) -> float | None:
    """A cell's score k: the mean of its parsed readings, None if none parsed."""
    parsed = [r for r in readings if r is not None]
    return sum(parsed) / len(parsed) if parsed else None

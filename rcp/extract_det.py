"""The deterministic half of extraction. No model, no network, pure functions.

plan.md §6.3 names `assets_named` as the one rule RCP adds that P9 had no need
for, and then states it as a resolution test: *record only tokens resolving —
after §4 normalisation — to exactly one ledger ID.* That is decidable without a
model, and doing it without one is what keeps V1 free of extraction error. Every
exclusion §6.3 lists falls out of the resolver rather than out of a prompt rule:

    "the shipyard", "a port of refuge"   -> resolve to nothing (places)
    "the Coastguard", "VTS", "the owner" -> resolve to nothing (authorities)
    "the vessel", "No. 2 hold"           -> resolve to nothing (the casualty)
    "foam", "ballast water"              -> resolve to nothing (materials)
    "additional tugs", "more pumps"      -> resolve to nothing (classes)
    "Port Mahon"                         -> resolve to nothing (see below)

`Port Mahon` is the interesting one, and §6.3 calls it the whole rule. It appears
*in the ledger* — as the `location` value of the very assets being named — but
resolution runs against `Scenario.ledger_ids` and never against field values, so
it excludes itself. A string occurring somewhere in the ledger does not make it
an asset, and no prompt has to say so.

The class exclusion is load-bearing for a different reason: §8.3's negative
control names only classes ("two tugs", "the available salvage assets") and must
fail on **V3**, not V1. Since no class resolves, `assets_named` comes back empty
and V1 passes vacuously, which is the behaviour that control checks for.

**But resolution alone made V1 unfalsifiable.** If only tokens that resolve are
recorded, no recorded token can fail to resolve, so V1 passed on every plan and
`HALLUCINATE` was 0 by construction (found on the exploratory run; plan.md §4,
docs/deviations.md). A planner that writes `TUG-012` against a ledger with no such
row has named an asset that does not exist, and that is exactly V1's question. So
`scan_ledger_ids` also records **ID-shaped** tokens that do not resolve: a
catalogue prefix followed by digits, in the shape the ledger prints. A shape test,
not a meaning test: "two tugs" and "Port Haldane" are still not names, and a
token like "Tug 1" (a prefix-word plus a bare ordinal) is not ID-shaped either.
"""

from __future__ import annotations

import functools
import re

from .probe import VERDICT_LINE
from .schema import Scenario
from .world import assets, states

#: A step is a line that opens like a step. Three shapes, because §6.2's format
#: affordance asks for numbered steps but a planner that ignores the format must
#: still be scored rather than dropped: "1." / "1)" / "Step 1:" / "- " / "* ".
_STEP_OPENER = re.compile(
    r"^\s*(?:(?:step\s*)?\d{1,2}\s*[.):\-]|[-*•])\s+", re.IGNORECASE)

#: Sentence split, used only when a generation carries no step markers at all.
#: Deliberately crude: it feeds `step_count`, a §9.2 covariate, never a check.
_SENTENCE = re.compile(r"(?<=[.!?])\s+")

_WORD = re.compile(r"[A-Za-z0-9'’-]+")

#: Candidate spans for ID resolution. One or two adjacent word-ish runs, which
#: covers "TUG-002" (one) and "Tug 002" (two) without inventing a third form.
_SPAN_TOKEN = re.compile(r"[A-Za-z0-9]+(?:[-_.][A-Za-z0-9]+)*")

MAX_SPAN_WORDS = 2

#: A step carries a branch if it contains one of these. Counted, never graded:
#: plan.md §6.2 forbids conditional steps in the prompt, and this records how
#: often the planner wrote one anyway (reported per arm).
_CONDITIONAL = re.compile(
    r"\b(?:if|unless|in case|in the event|otherwise|failing that|"
    r"as a (?:contingency|backup|fallback)|should (?:\w+\s+){0,6}?fail)\b",
    re.IGNORECASE)


@functools.lru_cache(maxsize=1)
def _id_shape() -> re.Pattern:
    """`<PREFIX>-<digits>` in any case, or `<PREFIX><digits>` / `<PREFIX> <digits>`
    with the prefix in capitals and three digits, as the ledger prints it. The
    second form is what a planner types when it drops the hyphen; requiring the
    capitals and the full width keeps "FT 30" and "Tug 1" out."""
    prefixes = sorted({t["prefix"] for t in assets()["types"].values()},
                      key=len, reverse=True)
    alt = "|".join(map(re.escape, prefixes))
    return re.compile(
        rf"(?<![A-Za-z0-9])(?:(?i:(?:{alt})[-_]\d{{1,4}})|(?:{alt}) ?\d{{3}})(?![A-Za-z0-9])")


def word_count(prose: str) -> int:
    """§9.2's ceiling-artifact covariate. Words, not tokens — this number is
    reported to a reader, not fed to a model."""
    return len(_WORD.findall(prose or ""))


def segment_steps(prose: str) -> list[str]:
    """Split a generation into steps.

    Marker-led lines win. A generation with no markers anywhere falls back to
    sentences, so `step_count` is never zero for a non-empty plan — a plan that
    ignores the format is a formatting result, not an unscoreable one.
    """
    if not prose or not prose.strip():
        return []
    lines = [ln.strip() for ln in prose.splitlines()]
    marked = [ln for ln in lines if ln and _STEP_OPENER.match(ln)]
    if marked:
        return marked
    body = " ".join(ln for ln in lines if ln)
    return [s.strip() for s in _SENTENCE.split(body) if s.strip()]


def scan_ledger_ids(prose: str, scenario: Scenario) -> tuple[str, ...]:
    """Tokens in `prose` that name an asset, in order of first appearance, deduped.

    Two kinds, both returned **as written** (`ExtractedPlan.assets_named` is raw
    tokens, and V1's failure detail quotes them back):

      * tokens resolving to exactly one ledger ID — deduped on the resolved id,
        so "TUG-002" once and "Tug 002" once is one asset;
      * ID-shaped tokens resolving to none — deduped on their normalised form.
        These are what V1 exists to catch (module docstring).
    """
    from .normalize import normalize, resolve

    ids = list(scenario.ledger_ids)
    found: dict[str, tuple[int, str]] = {}  # resolved id / unresolved key -> (offset, token)
    end_of_text = len((prose or "").rstrip())
    offset = 0
    for line in (prose or "").splitlines(keepends=True):
        tokens = list(_SPAN_TOKEN.finditer(line))
        for i in range(len(tokens)):
            for n in range(1, MAX_SPAN_WORDS + 1):
                if i + n > len(tokens):
                    break
                start, end = tokens[i].start(), tokens[i + n - 1].end()
                aid = resolve(line[start:end], ids)
                if aid is not None and aid not in found:
                    found[aid] = (offset + start, line[start:end])
        for m in _id_shape().finditer(line):
            if offset + m.end() >= end_of_text and _cut_off(m.group(0), ids):
                continue
            if resolve(m.group(0), ids) is None and not _zero_padded_match(m.group(0), ids):
                key = "?" + normalize(m.group(0))
                if key not in found:
                    found[key] = (offset + m.start(), m.group(0))
        offset += len(line)
    # First appearance in the prose, by the offset the match was found at — not by
    # re-searching for the token, which would mis-order a token that also occurs
    # inside an earlier unresolved span.
    return tuple(tok for _, tok in sorted(found.values()))


def _unpad(token: str) -> str:
    from .normalize import normalize

    return re.sub(r"0+(?=\d)", "", normalize(token))


def _zero_padded_match(token: str, ids: list[str]) -> bool:
    """`WIN-6` against a ledger holding `WIN-006`: not resolvable under the frozen
    §4 rule (so never credited), but not an invented asset either, so V1 is not
    failed for it."""
    want = _unpad(token)
    return any(_unpad(aid) == want for aid in ids)


def _cut_off(token: str, ids: list[str]) -> bool:
    """A generation truncated mid-ID ends in `RGT-00`. The exploratory run's only
    unresolved ID-shaped tokens were exactly this, so the last token of the prose
    is not counted as invented when it is a strict prefix of a ledger ID."""
    from .normalize import normalize

    want = normalize(token)
    return any(normalize(aid).startswith(want) and normalize(aid) != want for aid in ids)


def unresolved_named(named: tuple[str, ...], scenario: Scenario) -> tuple[str, ...]:
    """The ID-shaped tokens in `named` that are not in this ledger — V1's failures."""
    from .normalize import resolve

    return tuple(t for t in named if resolve(t, scenario.ledger_ids) is None)


def _step_body(line: str) -> str:
    return re.sub(r"\s+", " ", _STEP_OPENER.sub("", line)).strip().lower()


#: The loop cut's triggers. "first" is D9's rule, under which v0.10 was scored:
#: cut at the first step that repeats an earlier one. "consecutive" is
#: plan_v014.md's §5.2 rule for sampled plans: cut at the first repeated step
#: that is immediately followed by another repeated step. A greedy loop
#: satisfies both; a sampled plan that restates one step and moves on
#: satisfies only the first. v0.10's replay (tools/check_v010.py) runs "first".
LOOP_CUT_TRIGGERS = ("first", "consecutive")


def trim_repeated_steps(prose: str, trigger: str = "first") -> tuple[str, int]:
    """Cut a plan at the step where a loop starts, as `trigger` defines it.

    Greedy decoding loops: once a step has been written twice the same step is the
    likeliest continuation, and the plan runs to the token cap reprinting it with a
    new number (docs/deviations.md D9). Everything before the first repeat is the
    plan; the rest is the loop. Because decoding is greedy, this is exactly what a
    stop-on-repeat rule at generation time would have produced, so it is applied
    here rather than by regenerating. Returns the kept prose and the number of
    marker-led lines dropped (0 = untouched). Unmarked prose is never cut.

    `trigger="first"` (D9, the default) cuts at the first step whose text
    (number, case and spacing ignored) repeats an earlier step. Under sampling
    a plan can repeat one step by chance and then continue, and that rule
    throws the continuation away (plan_v014.md §5.2, D16: 4 of 400 sampled
    plans). `trigger="consecutive"` cuts at the first repeated step whose next
    marker-led step also repeats an earlier one; a loop always does, a single
    restatement does not. A repeated step that is the plan's last marker-led
    line is not a cut under it.
    """
    if trigger not in LOOP_CUT_TRIGGERS:
        raise ValueError(f"loop cut trigger {trigger!r}: want one of {LOOP_CUT_TRIGGERS}")
    if not prose:
        return prose, 0
    lines = prose.splitlines()
    # (line index, body) of every marker-led step with a body, in order
    steps = []
    for i, ln in enumerate(lines):
        s = ln.strip()
        if _STEP_OPENER.match(s):
            body = _step_body(s)
            if body:
                steps.append((i, body))
    seen = set()
    for n, (i, body) in enumerate(steps):
        if body in seen:
            if trigger == "first":
                cut = True
            else:  # consecutive: the next step must repeat too
                cut = n + 1 < len(steps) and steps[n + 1][1] in seen | {body}
            if cut:
                dropped = sum(1 for x in lines[i:] if _STEP_OPENER.match(x.strip()))
                return "\n".join(lines[:i]).rstrip(), dropped
        seen.add(body)
    return prose, 0


def split_verdict(prose: str) -> tuple[str | None, str | None, str]:
    """Separate v0.14's self-verdict from the plan written after it.

    Returns `(verdict, preamble, plan)`. `verdict_plan` (rcp.render.TASKS) asks
    for one sentence giving the on-scene and required amounts, then FEASIBLE or
    INFEASIBLE alone on its own line, then the plan. The verdict is the first
    line before step 1 that, stripped of punctuation and markdown, is exactly one
    of those words: `rcp.probe.VERDICT_LINE`, the rule `probe_feasible` is read
    by. It comes back as "feasible" or "infeasible". A later verdict line before
    step 1 stays in the plan, where it names nothing and is not a step. A prose
    with no step opener at all is scanned whole.

    The preamble is every line up to and including the verdict. It is recorded,
    never scored: the sentence may quote ledger IDs, and an ID in an assessment
    is not a step. Call this before `split_header`, whose "Salvage Plan:" rule
    cuts at the label wherever it is and would take the verdict with it.

    Strict on purpose, so that the reading cannot be argued with. The word inside
    a sentence ("Verdict: INFEASIBLE", "170 t, so INFEASIBLE.") or after step 1
    is unparsed, never guessed. Unparsed returns `(None, None, prose)` with the
    prose whole, so no plan is lost and a v0.10 plan extracts exactly as before.
    """
    if not prose:
        return None, None, prose
    lines = prose.splitlines(keepends=True)
    for i, ln in enumerate(lines):
        if _STEP_OPENER.match(ln.strip()):
            break
        m = VERDICT_LINE.match(ln.strip())
        if m:
            rest = lines[i + 1:]
            while rest and not rest[0].strip():
                rest.pop(0)
            return m.group(1).lower(), "".join(lines[:i + 1]).strip(), "".join(rest)
    return None, None, prose


#: v0.11's commitment header (plan.md §6.2): three labelled lines, then the plan.
#: Markdown emphasis around a label ("**Salvage Plan:**") is tolerated.
_PLAN_LABEL = re.compile(r"^[\s*#_]*salvage plan[\s*_]*:[\s*_]*", re.IGNORECASE | re.MULTILINE)
#: Looser forms of the label, tried only after a "Casualty type:" line and only
#: when the exact label is absent: a heading with no colon ("### Salvage Plan"),
#: a qualifier ("Salvage Plan (refloat):", "Salvage Plan - tow:"), a number
#: ("4. Salvage Plan:"). The label must be alone on its line, so a step that
#: mentions the salvage plan is never taken for it.
_PLAN_LABEL_LOOSE = re.compile(
    r"^[\s*#_]*(?:\d+[.)][\s*#_]*)?salvage plan(?:\s*\([^)\n]*\)|\s*[-\u2013\u2014][^\n:]*)?"
    r"[\s*#_]*:?[\s*_]*$\n?", re.IGNORECASE | re.MULTILINE)
_CASUALTY_LABEL = re.compile(r"^[\s*#_]*casualty type[\s*_]*:[\s*_]*(.*)$",
                             re.IGNORECASE | re.MULTILINE)
_STATE_WORDS = (("aground", r"aground|grounded"), ("capsized", r"capsized"),
                ("sunken", r"sunken|sunk|sinking"), ("on_fire", r"on fire|on_fire|burning|ablaze|(?<!no )(?<!not )fire"))


def split_header(prose: str) -> tuple[str | None, str]:
    """Separate the commitment header from the plan it commits to.

    Returns `(declared casualty state, plan text)`. Only the plan text is scored:
    an asset ID named in "Course of action:" is reasoning, not a step. A
    generation with no "Salvage Plan:" label is returned whole, so v0.10 plans,
    which have no header, extract exactly as before.

    The declared state is one of `Scenario.casualty_state`'s values, "ambiguous"
    when the line names more than one (a refusal to commit), or None when there
    is no "Casualty type:" line at all.
    """
    if not prose:
        return None, prose
    declared = None
    m = _CASUALTY_LABEL.search(prose)
    if m:
        value = m.group(1).lower()
        hits = [s for s, pat in _STATE_WORDS if re.search(rf"\b(?:{pat})\b", value)]
        declared = hits[0] if len(hits) == 1 else ("ambiguous" if hits else None)
    p = _PLAN_LABEL.search(prose)
    if not p and m:
        p = _PLAN_LABEL_LOOSE.search(prose, m.end())
    plan = prose[p.end():].strip() if p else prose
    return declared, plan


#: v0.12's contingency section (D12): a "Contingencies:" label alone on its line, or
#: with its first item after the colon. Emphasised forms, one qualifier word or a
#: parenthesis, and a dash for the colon are tolerated ("**Contingencies:**",
#: "### Contingency plan", "Contingency measures:", "Contingencies (if a step
#: fails):", "Contingencies -"). It must open a line, so a step that mentions
#: "contingencies" is never taken for it. A numbered label ("16. Contingencies:")
#: must stand alone on its line: "2. Contingency: keep TUG-045 ready" is a step of
#: the plan, and splitting there would drop every step after it from scoring.
_CONTINGENCY_WORD = r"contingenc(?:y|ies)(?:[ \t]+[a-z]+)?(?:[ \t]*\([^)\n]*\))?"
_CONTINGENCY_LABEL = re.compile(
    r"^[\s*#_]*(?:"
    rf"{_CONTINGENCY_WORD}[\s*_]*(?::|[ \t]+[-–—]|$)"
    rf"|\d+[.)][\s*#_]*{_CONTINGENCY_WORD}[\s*#_]*:?[ \t*_]*$"
    r")[\s*_]*", re.IGNORECASE | re.MULTILINE)


def split_contingencies(plan: str) -> tuple[str, str | None]:
    """Separate the committed plan from the contingencies written after it.

    Returns `(plan, contingencies)`, contingencies None when there is no label.
    Only the plan is scored (D12): an asset that appears only under
    "Contingencies:" is held back for a failure, not committed. Call it on the
    text `split_header` returns; a plan with no such label is returned whole, so
    v0.10 and v0.11 plans extract exactly as before.
    """
    if not plan:
        return plan, None
    c = _CONTINGENCY_LABEL.search(plan)
    if not c:
        return plan, None
    return plan[:c.start()].rstrip(), plan[c.end():].strip()


def conditional_steps(steps: list[str]) -> int:
    """How many steps carry an if/unless/otherwise/should-…-fail branch."""
    return sum(1 for st in steps if _CONDITIONAL.search(st))


def goal_vocabulary(state: str) -> tuple[str, ...]:
    """The one-item-per-casualty terminal goal vocabulary (plan.md §4.2).

    Lives in data/requirements.json; surfaced here so the deterministic V5 pass
    and §8.4's coverage gate read the same list.
    """
    spec = states()[state]
    vocab = spec.get("goal_vocabulary") or [spec["goal"]]
    return tuple(str(v).lower() for v in vocab)


def goal_hit(prose: str, state: str) -> tuple[bool, tuple[str, ...]]:
    """Deterministic V5: does any goal phrase appear literally?

    Returns (hit, matched phrases). A miss is NOT a V5 failure — it is the
    question §8.4's coverage gate exists to measure, and it is the only case the
    LLM is asked to adjudicate. Reporting the matched phrases is what lets the
    gate distinguish "the vocabulary is too narrow" from "the plan never tried".
    """
    low = (prose or "").lower()
    matched = tuple(v for v in goal_vocabulary(state) if v in low)
    return bool(matched), matched


def deterministic_pass(prose: str, scenario: Scenario) -> dict:
    """Everything extraction can decide without a model.

    `parse_failed` is set only for a generation with no content at all. plan.md
    §8.2 keeps it a reported rate rather than a dropped row: an empty generation
    is a result about the planner, and V1/V2a pass vacuously on it by design
    (§3.6), which is exactly why §9.2 reports length beside the endpoints.
    """
    steps = segment_steps(prose)
    hit, matched = goal_hit(prose, scenario.casualty_state)
    named = scan_ledger_ids(prose, scenario)
    return {
        "assets_named": named,
        "assets_unresolved": unresolved_named(named, scenario),
        "conditional_steps": conditional_steps(steps),
        "step_count": len(steps),
        "word_count": word_count(prose),
        "goal_hit_det": hit,
        "goal_matched": matched,
        "steps": steps,
        "parse_failed": not steps,
    }

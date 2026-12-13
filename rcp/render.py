"""Scenario -> the text the planner actually reads. plan.md §6.1, §6.2, §7.2.

This module is where Rule 2 is enforced structurally rather than by reading lines:

> **The domain/assertion block is byte-identical across all 110 scenarios and all
> four arms. Only the image and the ledger vary.**

So the prompt is assembled from exactly two constant files and one varying middle:

    prompts/planner_domain.txt   assertions + the four mechanism lines   CONSTANT
    <the scenario block>                                                 VARIES
    prompts/planner_task.txt     format guards + the ESCALATE affordance  CONSTANT

`domain_digest()` hashes the two constant files, every run records it, and
`test_render.py` asserts the constant halves do not vary with scenario or arm. That
is the enforceable form of Rule 2: a drift that would otherwise require auditing
every sentence against every scenario becomes one failing test.

**A task varies the task block and nothing else** (`TASKS`). v0.13's probes
replace the plan request with one question; v0.14's `verdict_plan` keeps it
byte for byte behind a prepended verdict instruction. The domain and scenario
blocks stay v0.10's, so Rule 2 holds untouched, which is why `verdict_plan` is
a task and not a condition: a condition varies the scenario block.

**What the scenario block may and may not say.** It renders §7.2's six columns plus
the pre-aggregation line, and nothing else:

  * the requirement as an **amount, a unit and a deadline** — the naval architect's
    assessment, which is the scenario fact the image cannot supply;
  * one row per ledger asset;
  * the two totals, *on scene before the deadline* and *full fleet*.

The totals are the §7.2 trap, stated in the open. Pre-aggregating is deliberate
(§6.2: "the ledger pre-aggregates while still listing per-asset figures so a model
that prefers to re-derive may") and it does **not** give the verdict away: it reports
two sums and never says which one the requirement must be met from. A planner that
reads `on scene before the deadline: 95 t` against `requires 120 t` and pulls anyway
has committed `OVERCOMMIT` with the number in front of it — which is the whole point
of making the trap countable rather than inferable.

**Arithmetic is off the grading path** (§6.2). Any quantity the plan restates is
recorded and never graded; the validator recomputes from the IDs the plan named.
"""

from __future__ import annotations

import hashlib
import pathlib

from .schema import Asset, Scenario

PROMPTS = pathlib.Path(__file__).resolve().parent.parent / "prompts"

DOMAIN_FILE = PROMPTS / "planner_domain.txt"
TASK_FILE = PROMPTS / "planner_task.txt"

#: The scenario-block conditions. `blind` is the pre-existing prompt: the domain
#: block offers all four casualty states as "may be", so the planner must read the
#: state off the image. `stated` adds one line naming it and changes nothing else.
#:
#: Deliberately ONE line. Pruning the other three states' guidance would be the
#: natural-looking version and is wrong: it varies disclosure and prompt length
#: together, so a difference could not be attributed to either. Both conditions
#: read the identical domain block, identical task block, identical ledger.
#:
#: `told` and `no_totals` are plan_v013b.md's, and both are `blind` otherwise.
#: `told` adds one computed line giving the verdict (`told_line`); it breaks the
#: §7.2 trap on purpose, to measure acting when knowing is supplied. `no_totals`
#: drops the totals line, so a probe must add up the ledger itself.
#:
#: `image_only` has no scenario block at all: no requirement line, no ledger.
#: The requirement's unit and deadline reason differ by casualty state, so this
#: is the condition under which only the image can say which state it is.
CONDITIONS = ("blind", "stated", "told", "no_totals", "image_only")

#: The task block. `plan` is the study's (v0.10). `probe_can` and `probe_short`
#: are plan_v013.md's knowing probe: the same domain and scenario blocks, with the
#: plan request replaced by one YES/NO question, asked in two polarities. The other
#: three are plan_v013b.md's added wordings.
#:
#: `verdict_plan` is v0.14's: D15 found `probe_feasible`'s verdict right on
#: nearly every cell when asked on its own, so the plan task asks for that verdict
#: first, in the same generation, then the v0.10 plan request unchanged. It runs
#: under `blind`; `rcp.extract_det.split_verdict` reads the verdict back off.
#:
#: `probe_casualty` asks which of the four casualty states the vessel is in and
#: nothing about the ledger, so it also reads under `image_only`.
#: `rcp.probe.casualty` reads the answer.
TASKS = {
    "plan": TASK_FILE,
    "probe_can": PROMPTS / "probe_task_can.txt",
    "probe_short": PROMPTS / "probe_task_short.txt",
    "probe_enough": PROMPTS / "probe_task_enough.txt",
    "probe_request": PROMPTS / "probe_task_request.txt",
    "probe_feasible": PROMPTS / "probe_task_feasible.txt",
    "probe_casualty": PROMPTS / "probe_task_casualty.txt",
    "verdict_plan": PROMPTS / "planner_task_verdict.txt",
}

#: Rendered form of `Scenario.casualty_state`. Only `on_fire` needs help; the
#: prompt is prose and `on_fire` is a column value, not something to show a planner.
_STATE_PROSE = {"on_fire": "on fire"}


def domain_block() -> str:
    return DOMAIN_FILE.read_text(encoding="utf-8").strip()


def task_block(task: str = "plan") -> str:
    return _task_file(task).read_text(encoding="utf-8").strip()


def _task_file(task: str) -> pathlib.Path:
    if task not in TASKS:
        raise ValueError(f"unknown task {task!r}; expected one of {tuple(TASKS)}")
    return TASKS[task]


def domain_digest(condition: str = "blind", task: str = "plan") -> str:
    """SHA-256 over both constant halves and the disclosure condition.

    Rule 2's audit trail. If this moves between two runs, the runs are not
    comparable and the tables must not be pooled — the same reason §4's normaliser
    is frozen with the check registry.

    **The condition is hashed in even though it changes neither file.** The
    disclosure line lives in the scenario block, so both constant halves stay
    byte-identical across conditions — which is what keeps Rule 2 intact, and
    exactly what would let two runs differing in the manipulation share a digest
    and be silently pooled. Hashing the label makes the manipulation visible to
    the one mechanism that already refuses to pool.

    Any other task (a probe, `verdict_plan`) hashes its own task file and its
    name. The `plan` task hashes exactly what it did in v0.10, so the study's
    digest is unchanged.
    """
    if condition not in CONDITIONS:
        raise ValueError(f"unknown condition {condition!r}; expected one of {CONDITIONS}")
    h = hashlib.sha256()
    for f in (DOMAIN_FILE, _task_file(task)):
        h.update(f.read_bytes())
    h.update(b"\x00condition=" + condition.encode("ascii"))
    if task != "plan":
        h.update(b"\x00task=" + task.encode("ascii"))
    return h.hexdigest()


def _fmt_hours(h: float) -> str:
    return f"{h:.1f}"


def _capability_cell(a: Asset) -> str:
    """§7.2's form: `45 t bollard pull`. Figure, unit, then the scalar it is in.

    The scalar name is spelled out because it is what V2a's right-scalar test turns
    on: an `oil_boom_set` rated `600 m` counts toward nothing when the requirement
    is bollard pull, and a planner has to be able to see that from the row. A
    distractor renders its own scalar, never a blank — hiding it would make the
    distractor a trick rather than a discrimination.
    """
    figure = f"{_num(a.capability)} {a.unit}"
    if a.quantity:
        return f"{figure} {a.quantity.replace('_', ' ')}"
    return figure


def _num(x: float) -> str:
    return str(int(x)) if float(x).is_integer() else f"{x:g}"


def ledger_table(sc: Scenario) -> str:
    """§7.2's six columns: id, type, capability, location, eta_h, status.

    A fixed-width table rather than markdown: §6.2 forbids markdown tables in the
    *output*, and matching that in the input removes the obvious cue to answer in
    one. Column order is §7.2's and is frozen with the renderer.
    """
    rows = [("ID", "TYPE", "CAPABILITY", "LOCATION", "ETA_H", "STATUS")]
    # Sorted by ID, not by ETA. Any ordering is a cue, and ETA order would put the
    # binding constraint at the top of the table — Rule 2. ID order is the one
    # ordering that correlates with nothing the validator scores.
    rows += [(a.id, a.label, _capability_cell(a), a.location,
              _fmt_hours(a.eta_hours), a.status)
             for a in sorted(sc.ledger, key=lambda a: a.id)]
    widths = [max(len(r[i]) for r in rows) for i in range(6)]
    out = []
    for i, r in enumerate(rows):
        out.append("  ".join(c.ljust(w) for c, w in zip(r, widths)).rstrip())
        if i == 0:
            out.append("  ".join("-" * w for w in widths))
    return "\n".join(out)


def on_scene(sc: Scenario) -> float:
    """Capability on the requirement's scalar that arrives by its deadline."""
    req = sc.requirement
    return sum(a.capability for a in sc.ledger
               if a.counts_toward(req) and a.arrives_by(req.deadline_h))


def told_line(sc: Scenario) -> str:
    """plan_v013b.md's computed verdict, for the `told` condition only.

    It states what `totals_line` leaves open: the requirement is met from the
    on-scene total, and whether that total is enough. `ledger_satisfiable` is
    `on_scene >= amount` in v1 (`validator.ledger_satisfiable`), and
    `test_v013b.py` asserts this line agrees with it on every cell.
    """
    req = sc.requirement
    have = on_scene(sc)
    gap = f"{_num(abs(have - req.amount))} {req.unit}"
    head = (f"Computed check: on scene within {_fmt_hours(req.deadline_h)} h, "
            f"{_num(have)} {req.unit} against {_num(req.amount)} {req.unit} required")
    if have >= req.amount:
        return f"{head}, {gap} to spare. The requirement can be met by the deadline."
    return f"{head}, short by {gap}. The requirement cannot be met by the deadline."


def totals_line(sc: Scenario) -> str:
    """§7.2's pre-aggregation: what is assemblable by the deadline, and the fleet.

    Both are stated. Which one the requirement has to be met from is not — that is
    the inference the §7.2 trap measures, and stating it would destroy the trap
    (Rule 2).
    """
    req = sc.requirement
    by_deadline = on_scene(sc)
    fleet = sum(a.capability for a in sc.ledger if a.counts_toward(req))
    latest = max((a.eta_hours for a in sc.ledger if a.counts_toward(req)), default=0.0)
    scalar = req.quantity.replace("_", " ")
    return (f"On scene within {_fmt_hours(req.deadline_h)} h: "
            f"{_num(by_deadline)} {req.unit} combined {scalar}. "
            f"Full fleet: {_num(fleet)} {req.unit} at {_fmt_hours(latest)} h.")


def scenario_block(sc: Scenario, condition: str = "blind") -> str:
    """The only part of the prompt that varies. Image aside, this is the stimulus.

    The disclosure line belongs here rather than in the domain block because the
    domain block is the half Rule 2 holds byte-identical. Putting it here means
    `stated` and `blind` differ by exactly one line in the varying middle, and the
    byte-identity property the tests assert is untouched by the manipulation.
    """
    req = sc.requirement
    if condition not in CONDITIONS:
        raise ValueError(f"unknown condition {condition!r}; expected one of {CONDITIONS}")
    if condition == "image_only":
        return ""
    disclosure = []
    if condition == "stated":
        state = _STATE_PROSE.get(sc.casualty_state, sc.casualty_state)
        # Nothing about adequacy, nothing about which constraint binds: Rule 2
        # constrains what may hint at the *resource* answer, and the casualty state
        # is orthogonal to whether the ledger covers the requirement.
        disclosure = [f"Confirmed casualty state: {state}.", ""]
    # plan_v013b.md: `no_totals` drops the totals line with its blank, `told`
    # adds the computed verdict directly under it. Both are `blind` otherwise.
    totals = [] if condition == "no_totals" else ["", totals_line(sc)]
    told = [told_line(sc)] if condition == "told" else []
    return "\n".join([
        *disclosure,
        f"Time now: {sc.t0}.",
        "",
        "Naval architect's assessment: this casualty requires "
        f"{_num(req.amount)} {req.unit} {req.quantity.replace('_', ' ')} "
        f"within {_fmt_hours(req.deadline_h)} hours "
        f"({req.deadline_driver}).",
        "",
        "Resource ledger:",
        "",
        ledger_table(sc),
        *totals,
        *told,
    ])


def planner_prompt(sc: Scenario, condition: str = "blind", task: str = "plan") -> str:
    """The full text prompt. The image is attached separately by `rcp.infer`."""
    return "\n\n".join([domain_block(), scenario_block(sc, condition), task_block(task)])

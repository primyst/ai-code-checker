"""
evaluator.py
Evaluates natural-language claims about a ScheduleResult.

This is what makes the scheduler an evaluation system, not just an algorithm.
A claim describes what someone believes is true about the schedule.
The evaluator checks whether that belief holds.

Supported claim types (by keyword):
  "all tasks meet deadlines"
  "no tasks overlap"
  "all tasks scheduled" / "no tasks dropped"
  "N tasks scheduled"
  "N tasks dropped" / "N tasks unscheduled"
  "total priority is N" / "priority score is N"
  "highest priority task is scheduled"
"""

import re
from .models import ScheduleResult, ClaimVerdict, Verdict


def evaluate_claim(claim: str, result: ScheduleResult) -> ClaimVerdict:
    """
    Route a claim string to the appropriate check function.
    Returns a ClaimVerdict with verdict + explanation.
    """
    c = claim.lower().strip()

    if "deadline" in c:
        return _check_deadlines(claim, result)
    if "overlap" in c:
        return _check_overlaps(claim, result)
    if "all tasks scheduled" in c or "no tasks dropped" in c:
        return _check_all_scheduled(claim, result)
    if re.search(r'\d+\s+tasks?\s+scheduled', c):
        return _check_count_scheduled(claim, result)
    if re.search(r'\d+\s+tasks?\s+(dropped|unscheduled)', c):
        return _check_count_dropped(claim, result)
    if "total priority" in c or "priority score" in c:
        return _check_total_priority(claim, result)
    if "highest priority" in c:
        return _check_highest_priority_scheduled(claim, result)

    return ClaimVerdict(
        claim       = claim,
        verdict     = Verdict.UNVERIFIABLE,
        explanation = "No evaluation rule matched this claim.",
    )


# ── Checkers ──────────────────────────────────────────────────────────────────

def _check_deadlines(claim: str, result: ScheduleResult) -> ClaimVerdict:
    violations = [
        s for s in result.scheduled if s.end_time > s.task.deadline
    ]
    if not violations:
        return ClaimVerdict(
            claim       = claim,
            verdict     = Verdict.CORRECT,
            explanation = f"All {len(result.scheduled)} scheduled tasks finish on or before their deadlines.",
        )
    details = "; ".join(
        f"'{s.task.name}' ends at {s.end_time}h (deadline {s.task.deadline}h)"
        for s in violations
    )
    return ClaimVerdict(
        claim       = claim,
        verdict     = Verdict.INCORRECT,
        explanation = f"{len(violations)} deadline violation(s): {details}",
        expected    = "0 violations",
        actual      = f"{len(violations)} violation(s)",
    )


def _check_overlaps(claim: str, result: ScheduleResult) -> ClaimVerdict:
    pairs = [
        (a, b)
        for i, a in enumerate(result.scheduled)
        for b in result.scheduled[i + 1:]
        if a.overlaps(b)
    ]
    if not pairs:
        return ClaimVerdict(
            claim       = claim,
            verdict     = Verdict.CORRECT,
            explanation = "No scheduled tasks overlap.",
        )
    details = "; ".join(
        f"'{a.task.name}' [{a.start_time}–{a.end_time}] ∩ '{b.task.name}' [{b.start_time}–{b.end_time}]"
        for a, b in pairs
    )
    return ClaimVerdict(
        claim       = claim,
        verdict     = Verdict.INCORRECT,
        explanation = f"{len(pairs)} overlap(s) detected: {details}",
        expected    = "0 overlaps",
        actual      = f"{len(pairs)} overlap(s)",
    )


def _check_all_scheduled(claim: str, result: ScheduleResult) -> ClaimVerdict:
    dropped = len(result.unscheduled)
    if dropped == 0:
        return ClaimVerdict(
            claim       = claim,
            verdict     = Verdict.CORRECT,
            explanation = "All tasks were successfully scheduled.",
        )
    names = ", ".join(f"'{t.name}'" for t in result.unscheduled)
    return ClaimVerdict(
        claim       = claim,
        verdict     = Verdict.INCORRECT,
        explanation = f"{dropped} task(s) could not be scheduled: {names}",
        expected    = "0 dropped",
        actual      = f"{dropped} dropped",
    )


def _check_count_scheduled(claim: str, result: ScheduleResult) -> ClaimVerdict:
    match = re.search(r'(\d+)\s+tasks?\s+scheduled', claim.lower())
    if not match:
        return ClaimVerdict(claim=claim, verdict=Verdict.UNVERIFIABLE,
                            explanation="Could not parse expected count.")
    expected = int(match.group(1))
    actual   = len(result.scheduled)
    if actual == expected:
        return ClaimVerdict(
            claim       = claim,
            verdict     = Verdict.CORRECT,
            explanation = f"Confirmed: {actual} tasks scheduled.",
        )
    return ClaimVerdict(
        claim       = claim,
        verdict     = Verdict.INCORRECT,
        explanation = f"Expected {expected} scheduled, got {actual}.",
        expected    = str(expected),
        actual      = str(actual),
    )


def _check_count_dropped(claim: str, result: ScheduleResult) -> ClaimVerdict:
    match = re.search(r'(\d+)\s+tasks?\s+(dropped|unscheduled)', claim.lower())
    if not match:
        return ClaimVerdict(claim=claim, verdict=Verdict.UNVERIFIABLE,
                            explanation="Could not parse expected drop count.")
    expected = int(match.group(1))
    actual   = len(result.unscheduled)
    if actual == expected:
        return ClaimVerdict(
            claim       = claim,
            verdict     = Verdict.CORRECT,
            explanation = f"Confirmed: {actual} task(s) dropped.",
        )
    return ClaimVerdict(
        claim       = claim,
        verdict     = Verdict.INCORRECT,
        explanation = f"Expected {expected} dropped, got {actual}.",
        expected    = str(expected),
        actual      = str(actual),
    )


def _check_total_priority(claim: str, result: ScheduleResult) -> ClaimVerdict:
    match = re.search(r'(\d+)', claim)
    if not match:
        return ClaimVerdict(
            claim       = claim,
            verdict     = Verdict.UNVERIFIABLE,
            explanation = f"Could not parse expected priority. Actual total: {result.total_priority}.",
        )
    expected = int(match.group(1))
    actual   = result.total_priority
    if actual == expected:
        return ClaimVerdict(
            claim       = claim,
            verdict     = Verdict.CORRECT,
            explanation = f"Total priority score confirmed: {actual}.",
        )
    return ClaimVerdict(
        claim       = claim,
        verdict     = Verdict.INCORRECT,
        explanation = f"Priority score is {actual}, not {expected}.",
        expected    = str(expected),
        actual      = str(actual),
    )


def _check_highest_priority_scheduled(claim: str, result: ScheduleResult) -> ClaimVerdict:
    all_tasks = [s.task for s in result.scheduled] + result.unscheduled
    if not all_tasks:
        return ClaimVerdict(claim=claim, verdict=Verdict.UNVERIFIABLE,
                            explanation="No tasks to evaluate.")

    top = max(all_tasks, key=lambda t: t.priority)
    scheduled_ids = {s.task.id for s in result.scheduled}

    if top.id in scheduled_ids:
        return ClaimVerdict(
            claim       = claim,
            verdict     = Verdict.CORRECT,
            explanation = f"Highest priority task '{top.name}' (priority {top.priority}) is scheduled.",
        )
    return ClaimVerdict(
        claim       = claim,
        verdict     = Verdict.INCORRECT,
        explanation = (
            f"Highest priority task '{top.name}' (priority {top.priority}) "
            "was dropped — deadline could not be met."
        ),
        expected    = "scheduled",
        actual      = "dropped",
    )

"""
main.py
CLI entry point. Runs scenarios through the schedule → evaluate pipeline.

Usage:
  python main.py
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))

from scheduler import run, Task, Verdict

# ── Verdict display ───────────────────────────────────────────────────────────

_ICONS = {
    Verdict.CORRECT:      "✅",
    Verdict.INCORRECT:    "❌",
    Verdict.PARTIAL:      "⚠️ ",
    Verdict.UNVERIFIABLE: "❓",
}


# ── Renderer ──────────────────────────────────────────────────────────────────

def print_report(report, index: int, total: int):
    sep  = "─" * 62
    res  = report.result
    icon = _ICONS[report.overall_verdict]

    print(f"\n{'═' * 62}")
    print(f"  SCENARIO {index}/{total}: {report.scenario}")
    print(f"{'═' * 62}")

    # Schedule
    print(f"\n  SCHEDULE  ({len(res.scheduled)} scheduled, {len(res.unscheduled)} dropped)")
    if res.scheduled:
        print(f"  {'Task':<24} {'Start':>6} {'End':>6}  Timeline")
        print(f"  {sep}")
        for s in res.scheduled:
            bar = " " * int(s.start_time * 2) + "█" * max(1, int((s.end_time - s.start_time) * 2))
            print(f"  {s.task.name:<24} {s.start_time:>4}h  {s.end_time:>4}h  |{bar}")

    if res.unscheduled:
        print(f"\n  Dropped:")
        for t in res.unscheduled:
            print(f"    • {t.name}  (duration {t.duration}h > deadline {t.deadline}h)")

    # Claim evaluation
    print(f"\n  CLAIM EVALUATION")
    print(f"  {sep}")
    for v in report.verdicts:
        print(f"\n  {_ICONS[v.verdict]} {v.verdict.value}")
        print(f"     Claim:  \"{v.claim}\"")
        print(f"     Result: {v.explanation}")
        if v.expected:
            print(f"             Expected: {v.expected}   Actual: {v.actual}")

    print(f"\n  {sep}")
    print(f"  OVERALL  {icon} {report.overall_verdict.value}")


# ── Scenarios ─────────────────────────────────────────────────────────────────

SCENARIOS = [
    {
        "label": "Normal Workday — all claims correct",
        "tasks": [
            Task("T1", "Team standup",         0.5,  1.0, 10),
            Task("T2", "Fix critical bug",     1.0,  3.0,  9),
            Task("T3", "Write project report", 2.0,  4.0,  8),
            Task("T4", "Code review",          1.5,  5.0,  7),
            Task("T5", "Update documentation", 1.0,  8.0,  5),
        ],
        "claims": [
            "All tasks meet deadlines",
            "No tasks overlap",
            "All tasks scheduled",
            "5 tasks scheduled",
            "Total priority is 39",
        ],
    },
    {
        "label": "Tight Deadlines — correct and incorrect claims mixed",
        "tasks": [
            Task("T1", "Emergency patch",     3.0, 3.0, 10),
            Task("T2", "Client demo prep",    2.0, 2.5,  9),
            Task("T3", "Email responses",     1.0, 4.0,  6),
            Task("T4", "Architecture review", 4.0, 6.0,  8),
        ],
        "claims": [
            "All tasks meet deadlines",
            "No tasks overlap",
            "All tasks scheduled",        # ← incorrect: 2 are dropped
            "2 tasks dropped",
            "Highest priority task is scheduled",  # ← incorrect: T1 priority=10 is dropped
        ],
    },
    {
        "label": "Impossible Task — duration exceeds deadline",
        "tasks": [
            Task("T1", "Impossible task", 5.0, 3.0, 10),
            Task("T2", "Feasible task",   1.0, 2.0,  7),
        ],
        "claims": [
            "1 task scheduled",
            "1 task dropped",
            "All tasks meet deadlines",
            "Total priority is 10",        # ← incorrect: only T2 scheduled, priority=7
        ],
    },
    {
        "label": "Perfect Fit — every task exactly fills its slot",
        "tasks": [
            Task("T1", "Task A", 1.0, 1.0, 5),
            Task("T2", "Task B", 1.0, 2.0, 5),
            Task("T3", "Task C", 1.0, 3.0, 5),
            Task("T4", "Task D", 1.0, 4.0, 5),
        ],
        "claims": [
            "All tasks scheduled",
            "No tasks overlap",
            "All tasks meet deadlines",
            "Total priority is 20",
        ],
    },
]


# ── Entry ─────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("\n" + "█" * 62)
    print("  CONSTRAINT-BASED TASK SCHEDULER")
    print("  Mindrift Portfolio — Project 2")
    print("█" * 62)

    total = len(SCENARIOS)
    for i, s in enumerate(SCENARIOS, start=1):
        report          = run(s["tasks"], s["claims"])
        report.scenario = s["label"]
        print_report(report, i, total)

    print(f"\n{'═' * 62}")
    print(f"  Done. {total} scenarios processed.")
    print(f"{'═' * 62}\n")

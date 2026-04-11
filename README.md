# Constraint-Based Task Scheduler

A modular scheduling system that produces an optimal task schedule under hard
constraints — then evaluates natural-language claims about that schedule.

## What it does

**Scheduling layer:** Given tasks with durations, deadlines, and priorities,
produces a valid schedule using Earliest Deadline First (EDF). Tasks that
cannot meet their deadline are never forced in — they are explicitly dropped.

**Evaluation layer:** Takes a list of claims about the result (e.g. *"all tasks
meet deadlines"*, *"2 tasks dropped"*) and verifies each one against the
actual schedule. Returns a structured verdict per claim.

## Folder structure

```
constraint-scheduler/
├── main.py                  ← CLI entry point
├── README.md
└── src/
    └── scheduler/
        ├── __init__.py      ← public API
        ├── models.py        ← Task, ScheduleResult, ClaimVerdict, EvaluationReport
        ├── algorithm.py     ← EDF scheduler (produces ScheduleResult)
        ├── evaluator.py     ← evaluates claims against a ScheduleResult
        └── engine.py        ← pipeline: schedule → evaluate → report
```

## Run

```bash
python main.py
```

No external packages required. Python 3.10+.

## Example output

```
SCENARIO 2/4: Tight Deadlines — correct and incorrect claims mixed

  SCHEDULE  (2 scheduled, 2 dropped)
  Client demo prep         0.0h   2.0h  |████
  Email responses          2.0h   3.0h  |    ██

  Dropped:
    • Emergency patch  (duration 3.0h > deadline 3.0h)

  CLAIM EVALUATION
  ✅ CORRECT   "All tasks meet deadlines"
  ✅ CORRECT   "No tasks overlap"
  ❌ INCORRECT "All tasks scheduled"   → 2 task(s) dropped
  ✅ CORRECT   "2 tasks dropped"
  ❌ INCORRECT "Highest priority task is scheduled"
               → Task 'Emergency patch' (priority 10) was dropped
```

## Alignment with Mindrift

The evaluation layer is the core signal. The scheduler *produces* a result;
the evaluator *critiques* it — verifying whether stated assumptions about the
output actually hold. That maps directly to Mindrift's evaluation task.

| Module | Role |
|---|---|
| `algorithm.py` | Produces a schedule under hard constraints |
| `evaluator.py` | Checks claims: correct / incorrect / unverifiable |
| `engine.py` | Wires them together into one pipeline |
| `models.py` | Typed output at every stage |

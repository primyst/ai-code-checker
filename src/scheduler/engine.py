"""
engine.py
The scheduling + evaluation pipeline.

Flow:
  tasks + claims
    → algorithm.schedule()          # produce a schedule
    → evaluator.evaluate_claim()    # verify each claim against it
    → EvaluationReport              # structured result
"""

from .algorithm import schedule
from .evaluator import evaluate_claim
from .models    import Task, EvaluationReport


def run(tasks: list[Task], claims: list[str]) -> EvaluationReport:
    """
    Schedule the tasks, then evaluate every claim against the result.
    Returns a fully populated EvaluationReport.
    """
    result   = schedule(tasks)
    verdicts = [evaluate_claim(claim, result) for claim in claims]

    return EvaluationReport(
        scenario = "",          # caller sets this
        result   = result,
        verdicts = verdicts,
    )

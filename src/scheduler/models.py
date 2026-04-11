"""
models.py
Data types for the Constraint-Based Task Scheduler.
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Optional


class Verdict(Enum):
    CORRECT     = "CORRECT"
    INCORRECT   = "INCORRECT"
    PARTIAL     = "PARTIAL"
    UNVERIFIABLE = "UNVERIFIABLE"


@dataclass
class Task:
    id:       str
    name:     str
    duration: float   # hours
    deadline: float   # must finish by this hour (from t=0)
    priority: int     # 1–10


@dataclass
class ScheduledTask:
    task:       Task
    start_time: float
    end_time:   float

    def overlaps(self, other: "ScheduledTask") -> bool:
        return not (self.end_time <= other.start_time or self.start_time >= other.end_time)


@dataclass
class ScheduleResult:
    scheduled:   list[ScheduledTask]
    unscheduled: list[Task]

    @property
    def total_priority(self) -> int:
        return sum(s.task.priority for s in self.scheduled)

    @property
    def makespan(self) -> float:
        return self.scheduled[-1].end_time if self.scheduled else 0.0


@dataclass
class ClaimVerdict:
    claim:       str
    verdict:     Verdict
    explanation: str
    expected:    Optional[str] = None
    actual:      Optional[str] = None


@dataclass
class EvaluationReport:
    scenario:  str
    result:    ScheduleResult
    verdicts:  list[ClaimVerdict] = field(default_factory=list)

    @property
    def overall_verdict(self) -> Verdict:
        if any(v.verdict == Verdict.INCORRECT for v in self.verdicts):
            return Verdict.INCORRECT
        if any(v.verdict == Verdict.PARTIAL for v in self.verdicts):
            return Verdict.PARTIAL
        if self.verdicts and all(v.verdict == Verdict.CORRECT for v in self.verdicts):
            return Verdict.CORRECT
        return Verdict.UNVERIFIABLE

"""
algorithm.py
Earliest Deadline First (EDF) scheduler.

Responsibility: given a list of Tasks, produce a ScheduleResult.
No validation logic lives here.
"""

from .models import Task, ScheduledTask, ScheduleResult


def schedule(tasks: list[Task]) -> ScheduleResult:
    """
    Earliest Deadline First with priority tie-breaking.

    Sort order: earliest deadline first → highest priority first on ties.
    A task is scheduled only if it can complete before its deadline.
    Tasks that cannot fit are marked unscheduled — never forced in.
    """
    if not tasks:
        return ScheduleResult(scheduled=[], unscheduled=[])

    ordered = sorted(tasks, key=lambda t: (t.deadline, -t.priority))

    scheduled:   list[ScheduledTask] = []
    unscheduled: list[Task]          = []
    current_time = 0.0

    for task in ordered:
        end = current_time + task.duration
        if end <= task.deadline:
            scheduled.append(ScheduledTask(task=task, start_time=current_time, end_time=end))
            current_time = end
        else:
            unscheduled.append(task)

    return ScheduleResult(scheduled=scheduled, unscheduled=unscheduled)

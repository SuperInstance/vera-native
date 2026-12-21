"""VN-03: durable retries, permanent failure, and saga compensation."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

from lab.result import ExperimentResult


class NonRetryableError(RuntimeError):
    pass


@dataclass
class Step:
    name: str
    action: Callable[[], str]
    compensate: Callable[[], str] | None = None


class WorkflowModel:
    def __init__(self, max_attempts: int = 3) -> None:
        self.max_attempts = max_attempts
        self.completed: dict[str, str] = {}
        self.attempts: dict[str, int] = {}
        self.compensations: list[str] = []
        self.sleeps: list[float] = []

    def run(self, steps: list[Step], crash_before: str | None = None) -> dict[str, str]:
        completed_stack: list[Step] = []
        try:
            for step in steps:
                if step.name in self.completed:
                    completed_stack.append(step)
                    continue
                if crash_before == step.name:
                    raise RuntimeError("simulated host crash before step")
                for attempt in range(1, self.max_attempts + 1):
                    self.attempts[step.name] = attempt
                    try:
                        self.completed[step.name] = step.action()
                        break
                    except NonRetryableError:
                        raise
                    except RuntimeError:
                        if attempt == self.max_attempts:
                            raise
                        self.sleeps.append(float(attempt))
                completed_stack.append(step)
            return dict(self.completed)
        except NonRetryableError:
            for step in reversed(completed_stack):
                if step.compensate is not None:
                    self.compensations.append(step.compensate())
            raise


def run() -> ExperimentResult:
    action_calls = {"reserve": 0, "publish": 0}

    def reserve() -> str:
        action_calls["reserve"] += 1
        if action_calls["reserve"] < 3:
            raise RuntimeError("transient reservation failure")
        return "reservation-1"

    def publish() -> str:
        action_calls["publish"] += 1
        return "publication-1"

    workflow = WorkflowModel(max_attempts=3)
    steps = [
        Step("reserve", reserve, lambda: "reservation-released"),
        Step("publish", publish),
    ]
    try:
        workflow.run(steps, crash_before="publish")
    except RuntimeError as error:
        assert str(error) == "simulated host crash before step"
    result = workflow.run(steps)

    permanent = WorkflowModel(max_attempts=5)
    permanent_steps = [
        Step("reserve", lambda: "reservation-2", lambda: "reservation-2-released"),
        Step("accept", lambda: (_ for _ in ()).throw(NonRetryableError("bad contract"))),
    ]
    permanent_rejected = False
    try:
        permanent.run(permanent_steps)
    except NonRetryableError:
        permanent_rejected = True

    assert result == {"reserve": "reservation-1", "publish": "publication-1"}
    assert action_calls == {"reserve": 3, "publish": 1}
    assert permanent_rejected
    assert permanent.attempts["accept"] == 1
    assert permanent.compensations == ["reservation-2-released"]

    return ExperimentResult(
        experiment_id="VN-03",
        title="Workflow retry and compensation semantics",
        axes=("cloudflare_workflow_first", "recovery"),
        hypothesis=(
            "Memoized completed steps avoid repeating local work after a crash; "
            "permanent errors avoid retry and run registered compensation in reverse order."
        ),
        falsifier=(
            "A completed step executes twice after replay, a permanent error is retried, "
            "or compensation runs in forward order."
        ),
        observations={
            "transient_action_calls": action_calls,
            "durable_sleep_schedule": workflow.sleeps,
            "permanent_attempt_count": permanent.attempts["accept"],
            "compensations": permanent.compensations,
        },
        simulated=("Workflow durability, retry timer, crash boundary, and compensation storage."),
        not_proven=(
            "Cloudflare Workflows serialization constraints, actual retry configuration, "
            "instance limits, and atomicity of external compensation.",
        ),
    )

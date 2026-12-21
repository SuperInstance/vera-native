"""Result vocabulary for experiments; no product semantics live here."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class ExperimentResult:
    experiment_id: str
    title: str
    axes: tuple[str, ...]
    hypothesis: str
    falsifier: str
    observations: dict[str, Any]
    simulated: tuple[str, ...] = ()
    not_proven: tuple[str, ...] = ()
    local_status: str = "passed"
    evidence_origin: str = "local_execution_with_simulated_platform_boundaries"
    hosted_status: str = "not_run"
    details: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        for field_name in ("axes", "simulated", "not_proven"):
            if isinstance(getattr(self, field_name), str):
                raise TypeError(f"{field_name} must be a tuple, not a bare string")

    def as_dict(self) -> dict[str, Any]:
        return {
            "experiment_id": self.experiment_id,
            "title": self.title,
            "axes": list(self.axes),
            "hypothesis": self.hypothesis,
            "falsifier": self.falsifier,
            "local_status": self.local_status,
            "hosted_status": self.hosted_status,
            "evidence_origin": self.evidence_origin,
            "observations": self.observations,
            "simulated": list(self.simulated),
            "not_proven": list(self.not_proven),
            "details": self.details,
        }

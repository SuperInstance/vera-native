"""VN-07: cold-start memory, cited beliefs, and instrument-era invalidation."""

from __future__ import annotations

import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from lab.canonical import canonical_bytes, digest
from lab.result import ExperimentResult


@dataclass(frozen=True)
class Belief:
    belief_id: str
    statement: str
    citations: tuple[str, ...]
    instrument_era: str


class MemoryLog:
    def __init__(self) -> None:
        self.events: list[dict[str, Any]] = []

    def append(
        self, event_id: str, kind: str, instrument_era: str, payload: dict[str, Any]
    ) -> dict[str, Any]:
        if any(event["event_id"] == event_id for event in self.events):
            raise ValueError("event IDs must be unique")
        previous = self.events[-1]["event_hash"] if self.events else "0" * 64
        body = {
            "event_id": event_id,
            "kind": kind,
            "instrument_era": instrument_era,
            "payload": payload,
            "previous": previous,
        }
        event = {**body, "event_hash": digest(body)}
        self.events.append(event)
        return event

    def to_jsonl(self) -> bytes:
        return b"".join(canonical_bytes(event) + b"\n" for event in self.events)

    def load_jsonl(self, raw: bytes) -> None:
        import json

        loaded = [json.loads(line) for line in raw.splitlines() if line]
        previous = "0" * 64
        for event in loaded:
            body = {key: value for key, value in event.items() if key != "event_hash"}
            if event["previous"] != previous or event["event_hash"] != digest(body):
                raise ValueError("memory chain does not verify")
            previous = event["event_hash"]
        self.events = loaded

    def current_era(self) -> str:
        for event in reversed(self.events):
            if event["kind"] == "instrument_changed":
                return event["instrument_era"]
        return self.events[0]["instrument_era"] if self.events else "unmeasured"

    def evaluate(self, belief: Belief) -> dict[str, Any]:
        by_id = {event["event_id"]: event for event in self.events}
        retracted = {
            event["payload"]["target"]
            for event in self.events
            if event["kind"] == "calibration_retracted"
        }
        if not belief.citations or any(citation not in by_id for citation in belief.citations):
            return {"belief_id": belief.belief_id, "status": "demoted", "reason": "missing_citation"}
        if any(citation in retracted for citation in belief.citations):
            return {"belief_id": belief.belief_id, "status": "demoted", "reason": "evidence_retracted"}
        if belief.instrument_era != self.current_era():
            return {
                "belief_id": belief.belief_id,
                "status": "demoted",
                "reason": "instrument_era_mismatch",
            }
        if any(by_id[citation]["instrument_era"] != belief.instrument_era for citation in belief.citations):
            return {"belief_id": belief.belief_id, "status": "demoted", "reason": "citation_era_mismatch"}
        return {"belief_id": belief.belief_id, "status": "active", "reason": "citations_reverified"}


def run() -> ExperimentResult:
    log = MemoryLog()
    log.append("evt-1", "calibration_observed", "instrument-a", {"score": 0.8})
    old = Belief("belief-a", "router calibration is 0.8", ("evt-1",), "instrument-a")
    initial = log.evaluate(old)
    log.append("evt-2", "instrument_changed", "instrument-b", {"reason": "new_model_and_verifier"})
    after_lens_change = log.evaluate(old)
    log.append("evt-3", "calibration_observed", "instrument-b", {"score": 0.75})
    new = Belief("belief-b", "router calibration is 0.75", ("evt-3",), "instrument-b")
    before_retraction = log.evaluate(new)
    log.append("evt-4", "calibration_retracted", "instrument-b", {"target": "evt-3"})
    after_retraction = log.evaluate(new)

    with tempfile.TemporaryDirectory(prefix="vera-native-memory-") as directory:
        path = Path(directory) / "memory.jsonl"
        path.write_bytes(log.to_jsonl())
        cold = MemoryLog()
        cold.load_jsonl(path.read_bytes())
        cold_old = cold.evaluate(old)
        cold_new = cold.evaluate(new)

    assert initial["status"] == "active"
    assert after_lens_change["reason"] == "instrument_era_mismatch"
    assert before_retraction["status"] == "active"
    assert after_retraction["reason"] == "evidence_retracted"
    assert cold_old == after_lens_change and cold_new == after_retraction

    return ExperimentResult(
        experiment_id="VN-07",
        title="Evidence-cited memory and cold-start rehydration",
        axes=("event_log_memory", "instrument_era"),
        hypothesis=(
            "An additive cited event log can rehydrate belief status after a cold start, "
            "demote old instrument calibration, and preserve corrections without rewriting history."
        ),
        falsifier=(
            "Old-era or retracted calibration remains active, or cold rehydration changes "
            "the belief verdicts."
        ),
        observations={
            "initial_status": initial["status"],
            "after_instrument_change": after_lens_change,
            "new_era_before_retraction": before_retraction["status"],
            "after_retraction": after_retraction,
            "cold_start_matches": cold_old == after_lens_change and cold_new == after_retraction,
            "active_beliefs_at_end": 0,
        },
        simulated=("Durable SQL storage and a model-generated self-model."),
        not_proven=(
            "Durable Object SQL migrations, concurrent writers, semantic belief extraction, "
            "large-log compaction, and git/event-log anchor reconciliation.",
        ),
    )

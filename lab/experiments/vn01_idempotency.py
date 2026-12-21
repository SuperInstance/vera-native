"""VN-01: at-least-once delivery needs an idempotent consumer boundary.

The queue is a deterministic local model. No Cloudflare Queues call is made.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from lab.canonical import digest
from lab.result import ExperimentResult


@dataclass(frozen=True)
class Delivery:
    delivery_id: str
    idempotency_key: str
    payload: dict[str, Any]
    attempt: int


class DeadLettered(RuntimeError):
    pass


class TransactionalConsumer:
    """Model one atomic inbox/effect transaction, not a hosted transaction."""

    def __init__(self, max_attempts: int = 3) -> None:
        self.max_attempts = max_attempts
        self.receipts: dict[str, dict[str, Any]] = {}
        self.effects: list[dict[str, Any]] = []
        self.dead_letters: list[dict[str, Any]] = []

    def handle(self, delivery: Delivery, *, poison: bool = False) -> dict[str, Any]:
        prior = self.receipts.get(delivery.idempotency_key)
        if prior is not None:
            return {**prior, "duplicate": True}
        if poison:
            if delivery.attempt < self.max_attempts:
                raise RuntimeError("retryable simulated failure")
            dead_letter = {
                "idempotency_key": delivery.idempotency_key,
                "attempt": delivery.attempt,
                "reason": "permanent_after_retry_budget",
                "payload_digest": digest(delivery.payload),
            }
            self.dead_letters.append(dead_letter)
            raise DeadLettered(dead_letter["reason"])

        receipt = {
            "idempotency_key": delivery.idempotency_key,
            "effect_digest": digest(delivery.payload),
            "duplicate": False,
        }
        # These two writes represent one transaction in the model.
        self.effects.append(dict(delivery.payload))
        self.receipts[delivery.idempotency_key] = receipt
        return dict(receipt)


def unsafe_crash_window() -> int:
    """Show why a non-transactional external effect needs its own idempotency."""
    external_effects = 0
    recorded_receipt = False
    for attempt in (1, 2):
        external_effects += 1
        if attempt == 1:
            # Crash after the remote effect but before recording its receipt.
            recorded_receipt = False
            continue
        if recorded_receipt:
            external_effects -= 1
    return external_effects


def run() -> ExperimentResult:
    consumer = TransactionalConsumer(max_attempts=2)
    event = Delivery("delivery-1", "issue-42:opened", {"issue": 42, "opened": True}, 1)
    first = consumer.handle(event)
    duplicate = consumer.handle(
        Delivery("delivery-2", event.idempotency_key, event.payload, 2)
    )
    poison = Delivery("delivery-3", "bad-event", {"invalid": True}, 1)
    try:
        consumer.handle(poison, poison=True)
    except RuntimeError:
        pass
    try:
        consumer.handle(
            Delivery("delivery-4", poison.idempotency_key, poison.payload, 2),
            poison=True,
        )
    except DeadLettered:
        pass

    assert first["duplicate"] is False
    assert duplicate["duplicate"] is True
    assert duplicate["effect_digest"] == first["effect_digest"]
    assert len(consumer.effects) == 1
    assert len(consumer.dead_letters) == 1
    unsafe_effects = unsafe_crash_window()
    assert unsafe_effects == 2

    return ExperimentResult(
        experiment_id="VN-01",
        title="At-least-once ingestion and idempotency",
        axes=("github_app_queues", "workflow_execution"),
        hypothesis=(
            "A stable idempotency key plus atomic inbox/effect storage suppresses "
            "duplicate local effects, while a crash around an external effect remains unsafe."
        ),
        falsifier=(
            "A duplicate key creates a second transactional effect, or the unsafe "
            "comparison incorrectly appears exactly-once."
        ),
        observations={
            "transactional_effect_count": len(consumer.effects),
            "duplicate_returned_original_receipt": True,
            "dead_letter_count": len(consumer.dead_letters),
            "unsafe_external_effect_count_after_crash": unsafe_effects,
        },
        simulated=(
            "Queue delivery, retry schedule, dead-letter storage, and transactional storage.",
        ),
        not_proven=(
            "Cloudflare Queues behavior, D1/Durable Object transaction integration, and "
            "idempotency of any real third-party API.",
        ),
        details={"receipt": first, "dead_letter": consumer.dead_letters[0]},
    )

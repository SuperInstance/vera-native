"""VN-02: leases need fencing tokens across awaits and process eviction."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from lab.result import ExperimentResult


class LeaseRejected(RuntimeError):
    pass


@dataclass
class DurableState:
    holder: str | None = None
    fencing_token: int = 0
    expires_at: float = 0.0
    next_sequence: int = 0
    events: list[dict[str, Any]] | None = None


class CoordinatedRun:
    """A small model of one strongly coordinated object with durable storage."""

    def __init__(self) -> None:
        self._storage = DurableState(events=[])
        self._memory: DurableState | None = None

    def _state(self) -> DurableState:
        if self._memory is None:
            stored = self._storage
            self._memory = DurableState(
                holder=stored.holder,
                fencing_token=stored.fencing_token,
                expires_at=stored.expires_at,
                next_sequence=stored.next_sequence,
                events=list(stored.events or []),
            )
        return self._memory

    def _persist(self, state: DurableState) -> None:
        self._storage = DurableState(
            holder=state.holder,
            fencing_token=state.fencing_token,
            expires_at=state.expires_at,
            next_sequence=state.next_sequence,
            events=list(state.events or []),
        )

    def restart(self) -> None:
        # Evict in-memory state; durable state remains.
        self._memory = None

    def acquire(self, holder: str, now: float, ttl: float) -> int:
        state = self._state()
        if state.holder is not None and now < state.expires_at:
            raise LeaseRejected("active lease belongs to another holder")
        state.holder = holder
        state.fencing_token += 1
        state.expires_at = now + ttl
        self._persist(state)
        return state.fencing_token

    def commit(self, holder: str, token: int, now: float, payload: str) -> int:
        state = self._state()
        if state.holder != holder or token != state.fencing_token:
            raise LeaseRejected("stale fencing token")
        if now >= state.expires_at:
            raise LeaseRejected("expired lease")
        assert state.events is not None
        state.events.append({"sequence": state.next_sequence, "payload": payload})
        state.next_sequence += 1
        self._persist(state)
        return state.next_sequence - 1


def run() -> ExperimentResult:
    run_object = CoordinatedRun()
    token_a = run_object.acquire("worker-a", now=0, ttl=5)

    # Worker A awaits non-storage I/O. Its lease expires and worker B takes over.
    token_b = run_object.acquire("worker-b", now=6, ttl=5)
    stale_rejected = False
    try:
        run_object.commit("worker-a", token_a, now=6, payload="stale")
    except LeaseRejected:
        stale_rejected = True
    sequence = run_object.commit("worker-b", token_b, now=7, payload="fresh")

    run_object.restart()
    token_c = run_object.acquire("worker-c", now=12, ttl=5)
    after_restart = run_object.commit("worker-c", token_c, now=13, payload="after-restart")
    old_holder_rejected = False
    try:
        run_object.commit("worker-b", token_b, now=13, payload="old")
    except LeaseRejected:
        old_holder_rejected = True

    assert stale_rejected and old_holder_rejected
    assert (sequence, after_restart) == (0, 1)
    assert token_c > token_b > token_a

    return ExperimentResult(
        experiment_id="VN-02",
        title="Lease fencing across interleaving and restart",
        axes=("durable_object_per_run", "lease_coordination"),
        hypothesis=(
            "A monotonically increasing fencing token rejects a stale worker even "
            "when its holder name is reused or in-memory state is rehydrated."
        ),
        falsifier="A stale token commits an event before or after durable-state rehydration.",
        observations={
            "stale_commit_rejected": stale_rejected,
            "old_holder_rejected_after_restart": old_holder_rejected,
            "committed_sequences": [sequence, after_restart],
            "fencing_tokens": [token_a, token_b, token_c],
        },
        simulated=("Durable Object storage, eviction, clock, and scheduling interleavings",),
        not_proven=(
            "Actual Durable Object placement, storage latency, alarm behavior, clock "
            "skew, and deployment-version interactions.",
        ),
    )

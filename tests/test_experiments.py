from __future__ import annotations

import json
import random
import tempfile
import unittest
from pathlib import Path

from lab.experiments.vn01_idempotency import (
    DeadLettered,
    Delivery,
    TransactionalConsumer,
    unsafe_crash_window,
)
from lab.experiments.vn02_lease_generation import CoordinatedRun, LeaseRejected
from lab.experiments.vn03_workflow_recovery import (
    NonRetryableError,
    Step,
    WorkflowModel,
)
from lab.experiments.vn04_oidc_policy import ClaimPolicy, valid_claims
from lab.experiments.vn05_dual_anchor import EvidenceChain, git_anchor, verify
from lab.experiments.vn06_scoped_verifier import Claim, Evidence, ScopedVerifier
from lab.experiments.vn07_memory_rehydration import Belief, MemoryLog
from lab.experiments.vn08_bounded_observation import (
    ProbeFailure,
    bounded_inventory,
    write_last,
)
from lab.experiments.vn09_value_routing import NoFeasiblePlan, Plan, select


class IdempotencyTests(unittest.TestCase):
    def test_many_duplicate_deliveries_have_one_effect(self) -> None:
        consumer = TransactionalConsumer()
        for attempt in range(1, 101):
            receipt = consumer.handle(
                Delivery(str(random.Random(attempt).random()), "stable-key", {"n": 1}, attempt)
            )
            self.assertEqual(receipt["effect_digest"], consumer.receipts["stable-key"]["effect_digest"])
        self.assertEqual(len(consumer.effects), 1)

    def test_distinct_keys_are_not_collapsed(self) -> None:
        consumer = TransactionalConsumer()
        for key in ("a", "b", "c"):
            consumer.handle(Delivery(key, key, {"key": key}, 1))
        self.assertEqual(len(consumer.effects), 3)

    def test_dead_letter_requires_retry_budget(self) -> None:
        consumer = TransactionalConsumer(max_attempts=2)
        with self.assertRaises(RuntimeError):
            consumer.handle(Delivery("1", "bad", {}, 1), poison=True)
        with self.assertRaises(DeadLettered):
            consumer.handle(Delivery("2", "bad", {}, 2), poison=True)
        self.assertEqual(len(consumer.dead_letters), 1)

    def test_external_crash_window_is_not_hidden(self) -> None:
        self.assertEqual(unsafe_crash_window(), 2)


class LeaseTests(unittest.TestCase):
    def test_active_lease_blocks_competitor(self) -> None:
        run = CoordinatedRun()
        run.acquire("a", 0, 5)
        with self.assertRaises(LeaseRejected):
            run.acquire("b", 4, 5)

    def test_fencing_rejects_stale_holder(self) -> None:
        run = CoordinatedRun()
        old = run.acquire("a", 0, 1)
        new = run.acquire("b", 2, 5)
        with self.assertRaises(LeaseRejected):
            run.commit("a", old, 2, "bad")
        self.assertEqual(run.commit("b", new, 2, "good"), 0)

    def test_same_holder_still_needs_current_token(self) -> None:
        run = CoordinatedRun()
        old = run.acquire("same", 0, 1)
        new = run.acquire("same", 2, 5)
        self.assertGreater(new, old)
        with self.assertRaises(LeaseRejected):
            run.commit("same", old, 2, "bad")

    def test_restart_preserves_durable_events_not_old_lease(self) -> None:
        run = CoordinatedRun()
        token = run.acquire("a", 0, 2)
        run.commit("a", token, 1, "kept")
        run.restart()
        new = run.acquire("b", 3, 2)
        self.assertEqual(run.commit("b", new, 3, "next"), 1)
        with self.assertRaises(LeaseRejected):
            run.commit("a", token, 3, "bad")


class WorkflowTests(unittest.TestCase):
    def test_transient_failure_retries_and_replay_memoizes(self) -> None:
        calls = 0

        def action() -> str:
            nonlocal calls
            calls += 1
            if calls < 3:
                raise RuntimeError("temporary")
            return "done"

        workflow = WorkflowModel()
        steps = [Step("one", action), Step("two", lambda: "second")]
        with self.assertRaisesRegex(RuntimeError, "host crash"):
            workflow.run(steps, crash_before="two")
        self.assertEqual(workflow.run(steps), {"one": "done", "two": "second"})
        self.assertEqual(calls, 3)

    def test_permanent_failure_does_not_retry_and_compensates_backward(self) -> None:
        attempts = 0

        def permanent() -> str:
            nonlocal attempts
            attempts += 1
            raise NonRetryableError("invalid")

        workflow = WorkflowModel(max_attempts=9)
        with self.assertRaises(NonRetryableError):
            workflow.run(
                [
                    Step("a", lambda: "a", lambda: "undo-a"),
                    Step("b", lambda: "b", lambda: "undo-b"),
                    Step("c", permanent),
                ]
            )
        self.assertEqual(attempts, 1)
        self.assertEqual(workflow.compensations, ["undo-b", "undo-a"])


class OidcTests(unittest.TestCase):
    def setUp(self) -> None:
        self.policy = ClaimPolicy()

    def test_exact_repository_workflow_and_time_allow(self) -> None:
        self.assertTrue(self.policy.authorize(valid_claims(), "lab:run", 1_100).allowed)

    def test_wrong_repository_id_denied_even_with_matching_name(self) -> None:
        claims = {**valid_claims(), "repository_id": "wrong"}
        decision = self.policy.authorize(claims, "lab:run", 1_100)
        self.assertFalse(decision.allowed)
        self.assertIn("immutable_repository_mismatch", decision.reasons)

    def test_mutable_repository_name_is_not_authority(self) -> None:
        claims = {**valid_claims(), "repository": "some-other/name"}
        self.assertTrue(self.policy.authorize(claims, "lab:run", 1_100).allowed)

    def test_missing_claims_fail_closed(self) -> None:
        self.assertFalse(self.policy.authorize({}, "lab:run", 1_100).allowed)

    def test_environment_is_required_for_evidence_write(self) -> None:
        self.assertFalse(self.policy.authorize(valid_claims(), "evidence:write", 1_100).allowed)
        claims = {**valid_claims(), "environment": "hosted-lab"}
        self.assertTrue(self.policy.authorize(claims, "evidence:write", 1_100).allowed)

    def test_expiration_and_workflow_change_denied(self) -> None:
        self.assertFalse(self.policy.authorize(valid_claims(), "lab:run", 1_301).allowed)
        claims = {**valid_claims(), "workflow_sha": "b" * 40}
        decision = self.policy.authorize(claims, "lab:run", 1_100)
        self.assertFalse(decision.allowed)
        self.assertIn("workflow_revision_not_allowed", decision.reasons)
        claims["workflow_ref"] = "SuperInstance/vera-native/.github/workflows/other.yml@refs/heads/main"
        self.assertFalse(self.policy.authorize(claims, "lab:run", 1_100).allowed)


class EvidenceTests(unittest.TestCase):
    def test_chain_detects_tamper_truncation_and_root_swap(self) -> None:
        chain = EvidenceChain()
        chain.append({"n": 1})
        chain.append({"n": 2})
        records = chain.export()
        self.assertTrue(verify(records, chain.root()))
        changed = [dict(record) for record in records]
        changed[0] = {**changed[0], "payload": {"n": 99}}
        self.assertFalse(verify(changed, chain.root()))
        self.assertFalse(verify(records[:1], chain.root()))
        self.assertFalse(verify(records, {**chain.root(), "count": 3}))

    def test_real_git_anchor_is_created(self) -> None:
        chain = EvidenceChain()
        chain.append({"local": True})
        commit = git_anchor(chain.root(), "a" * 64)
        self.assertRegex(commit, r"^[0-9a-f]{40}$")


class VerifierTests(unittest.TestCase):
    def test_scoped_property_passes_without_erasing_origin(self) -> None:
        verdict = ScopedVerifier().verify(Claim("arithmetic.sum", [1, 2], 3), Evidence("synthetic", 3))
        self.assertTrue(verdict.accepted)
        self.assertEqual(verdict.evidence_origin, "synthetic")
        self.assertEqual(verdict.proof_grade, "scoped_deterministic")

    def test_unsupported_or_model_only_claims_fail_closed(self) -> None:
        verifier = ScopedVerifier()
        self.assertFalse(
            verifier.verify(Claim("general.correctness", [], 0), Evidence("synthetic", 0)).accepted
        )
        self.assertFalse(
            verifier.verify(Claim("arithmetic.sum", [1], 1), Evidence("model_judged", 1)).accepted
        )

    def test_observation_and_recomputation_must_agree(self) -> None:
        verifier = ScopedVerifier()
        self.assertFalse(verifier.verify(Claim("arithmetic.sum", [1, 2], 4), Evidence("synthetic", 4)).accepted)
        self.assertFalse(verifier.verify(Claim("arithmetic.sum", [1, 2], 3), Evidence("replayed", 4)).accepted)


class MemoryTests(unittest.TestCase):
    def test_era_change_and_retraction_survive_cold_start(self) -> None:
        log = MemoryLog()
        log.append("e1", "calibration_observed", "a", {"score": 1})
        belief = Belief("b", "calibrated", ("e1",), "a")
        self.assertEqual(log.evaluate(belief)["status"], "active")
        log.append("e2", "instrument_changed", "b", {})
        self.assertEqual(log.evaluate(belief)["reason"], "instrument_era_mismatch")
        log.append("e3", "calibration_retracted", "b", {"target": "e1"})
        self.assertEqual(log.evaluate(belief)["reason"], "evidence_retracted")

        cold = MemoryLog()
        cold.load_jsonl(log.to_jsonl())
        self.assertEqual(cold.evaluate(belief), log.evaluate(belief))

    def test_tampered_jsonl_is_rejected(self) -> None:
        log = MemoryLog()
        log.append("e1", "calibration_observed", "a", {"score": 1})
        event = json.loads(log.to_jsonl())
        event["payload"]["score"] = 999
        with self.assertRaises(ValueError):
            MemoryLog().load_jsonl((json.dumps(event) + "\n").encode())


class ObservationTests(unittest.TestCase):
    def test_cap_receipt_and_unmeasured_items(self) -> None:
        result = bounded_inventory([["a", "b"], ["c"]], 1)
        self.assertEqual(result["page_count"], 1)
        self.assertTrue(result["cap_reached"])
        self.assertFalse(result["inventory_complete"])
        self.assertEqual(result["repositories"][-1]["state"], "UNMEASURED")

    def test_rate_limit_and_authorization_do_not_replace_output(self) -> None:
        for category in ("rate_limit", "authorization", "transient", "permanent"):
            with self.subTest(category=category), tempfile.TemporaryDirectory() as directory:
                output = Path(directory) / "atlas.json"
                output.write_text("old")
                with self.assertRaises(ProbeFailure):
                    write_last(output, [["a"], ProbeFailure(category)], 3)
                self.assertEqual(output.read_text(), "old")


class RoutingTests(unittest.TestCase):
    def setUp(self) -> None:
        self.plans = [
            Plan("best", 0.9, 0.2, 0.4, 0.01, frozenset({"verify"})),
            Plan("other", 0.5, 0.1, 0.2, 0.01, frozenset({"verify"})),
        ]
        self.kwargs = dict(
            budget=1,
            max_risk=0.1,
            required=frozenset({"verify"}),
            random_draw=0.9,
        )

    def test_high_risk_forces_greedy(self) -> None:
        choice = select(
            self.plans, requested_epsilon=1, high_risk_context=True, **self.kwargs
        )
        self.assertEqual(choice.plan_id, "best")
        self.assertEqual(choice.propensities, {"best": 1.0, "other": 0.0})

    def test_behavior_policy_records_every_feasible_propensity(self) -> None:
        for draw in [index / 20 for index in range(21)]:
            choice = select(
                self.plans,
                requested_epsilon=0.2,
                high_risk_context=False,
                **{**self.kwargs, "random_draw": draw},
            )
            self.assertEqual(set(choice.propensities), {"best", "other"})
            self.assertAlmostEqual(sum(choice.propensities.values()), 1.0)

    def test_no_least_bad_plan_when_all_infeasible(self) -> None:
        with self.assertRaises(NoFeasiblePlan):
            select(
                self.plans,
                requested_epsilon=0,
                high_risk_context=False,
                **{**self.kwargs, "budget": 0.01},
            )


if __name__ == "__main__":
    unittest.main()

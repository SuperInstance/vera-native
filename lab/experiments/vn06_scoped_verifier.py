"""VN-06: fail-closed, scoped verification with separate evidence origins."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from lab.result import ExperimentResult


@dataclass(frozen=True)
class Claim:
    domain: str
    inputs: list[int]
    expected: int


@dataclass(frozen=True)
class Evidence:
    origin: str
    observed: Any


@dataclass(frozen=True)
class Verdict:
    accepted: bool
    reason: str
    proof_grade: str = "none"
    evidence_origin: str = "unknown"


class ScopedVerifier:
    supported_domains = {"arithmetic.sum"}
    known_origins = {
        "synthetic",
        "model_judged",
        "simulated",
        "replayed",
        "physically_observed",
        "local_execution",
    }

    def verify(self, claim: Claim, evidence: Evidence) -> Verdict:
        if claim.domain not in self.supported_domains:
            return Verdict(False, "unsupported_domain", evidence_origin=evidence.origin)
        if evidence.origin not in self.known_origins:
            return Verdict(False, "unknown_evidence_origin", evidence_origin=evidence.origin)
        if evidence.origin == "model_judged":
            return Verdict(
                False,
                "origin_not_sufficient_for_deterministic_contract",
                evidence_origin=evidence.origin,
            )
        recomputed = sum(claim.inputs)
        if recomputed != claim.expected:
            return Verdict(False, "recomputed_value_mismatch", evidence_origin=evidence.origin)
        if evidence.observed != recomputed:
            return Verdict(False, "observation_mismatch", evidence_origin=evidence.origin)
        return Verdict(
            True,
            "scoped_property_verified",
            proof_grade="scoped_deterministic",
            evidence_origin=evidence.origin,
        )


def run() -> ExperimentResult:
    verifier = ScopedVerifier()
    claim = Claim("arithmetic.sum", [2, 3, 5], 10)
    accepted = verifier.verify(claim, Evidence("synthetic", 10))
    model_judged = verifier.verify(claim, Evidence("model_judged", 10))
    wrong_observation = verifier.verify(claim, Evidence("replayed", 11))
    unsupported = verifier.verify(Claim("general.correctness", [], 0), Evidence("synthetic", 0))
    wrong_expected = verifier.verify(Claim("arithmetic.sum", [2, 3], 10), Evidence("synthetic", 10))
    unknown = verifier.verify(claim, Evidence("vibes", 10))

    assert accepted.accepted
    assert accepted.evidence_origin == "synthetic"
    assert accepted.proof_grade == "scoped_deterministic"
    assert all(
        not verdict.accepted
        for verdict in (model_judged, wrong_observation, unsupported, wrong_expected, unknown)
    )

    return ExperimentResult(
        experiment_id="VN-06",
        title="Scoped fail-closed verification",
        axes=("dynamic_worker_verifier", "outcome_contracts"),
        hypothesis=(
            "A verifier can establish a narrow deterministic property while retaining "
            "the evidence origin and rejecting unsupported domains instead of generalizing."
        ),
        falsifier=(
            "An unsupported domain, model-only judgment, bad recomputation, or unknown "
            "evidence origin receives an accepting verdict."
        ),
        observations={
            "accepted_scoped_claim": accepted.accepted,
            "proof_grade": accepted.proof_grade,
            "evidence_origin_preserved": accepted.evidence_origin,
            "rejection_reasons": {
                "model_judged": model_judged.reason,
                "wrong_observation": wrong_observation.reason,
                "unsupported_domain": unsupported.reason,
                "wrong_expected": wrong_expected.reason,
                "unknown_origin": unknown.reason,
            },
        },
        simulated=("Outcome-contract parsing and generated-verifier isolation boundary."),
        not_proven=(
            "Dynamic Worker or Sandbox isolation, egress denial, resource limits, "
            "adversarial code safety, and semantic verification beyond arithmetic.",
        ),
    )

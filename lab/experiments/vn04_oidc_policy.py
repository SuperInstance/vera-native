"""VN-04: claim-to-capability policy after OIDC token authentication.

Synthetic claims test authorization only. Signature/JWKS verification and the real
GitHub-to-Cloudflare exchange are intentionally remote spike work.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any

from lab.canonical import digest
from lab.result import ExperimentResult


@dataclass(frozen=True)
class Decision:
    allowed: bool
    reasons: tuple[str, ...]
    receipt: dict[str, Any] | None = None


class ClaimPolicy:
    def __init__(self) -> None:
        self.repository_id = "1506285253"
        self.audience = "vera-native-lab"
        self.workflow_ref = (
            "SuperInstance/vera-native/.github/workflows/lab.yml@refs/heads/main"
        )
        self.allowed_workflow_shas = {"a" * 40}
        self.capabilities = {
            ("schedule", "refs/heads/main", None): {"lab:run"},
            ("workflow_dispatch", "refs/heads/main", None): {"lab:run"},
            ("workflow_dispatch", "refs/heads/main", "hosted-lab"): {
                "lab:run",
                "evidence:write",
            },
        }

    def authorize(
        self, claims: dict[str, Any], capability: str, now: float
    ) -> Decision:
        reasons: list[str] = []
        if claims.get("iss") != "https://token.actions.githubusercontent.com":
            reasons.append("unexpected_issuer")
        if claims.get("aud") != self.audience:
            reasons.append("unexpected_audience")
        if claims.get("repository_id") != self.repository_id:
            reasons.append("immutable_repository_mismatch")
        if claims.get("workflow_ref") != self.workflow_ref:
            reasons.append("workflow_identity_mismatch")
        workflow_sha = str(claims.get("workflow_sha", ""))
        if not re.fullmatch(r"[0-9a-f]{40}", workflow_sha):
            reasons.append("missing_or_invalid_workflow_sha")
        elif workflow_sha not in self.allowed_workflow_shas:
            reasons.append("workflow_revision_not_allowed")
        try:
            if float(claims["exp"]) <= now:
                reasons.append("expired")
            if float(claims["iat"]) > now + 60:
                reasons.append("issued_in_future")
        except (KeyError, TypeError, ValueError):
            reasons.append("invalid_temporal_claims")

        key = (
            str(claims.get("event_name")),
            str(claims.get("ref")),
            claims.get("environment"),
        )
        granted = self.capabilities.get(key, set())
        if capability not in granted:
            reasons.append("capability_not_granted_for_event_ref_environment")

        if reasons:
            return Decision(False, tuple(reasons))
        return Decision(
            True,
            (),
            {
                "repository_id": self.repository_id,
                "capability": capability,
                "workflow_sha": claims["workflow_sha"],
                "subject_digest": digest({"sub": claims.get("sub")}),
                "token_signature_authenticated": False,
            },
        )


def valid_claims() -> dict[str, Any]:
    return {
        "iss": "https://token.actions.githubusercontent.com",
        "aud": "vera-native-lab",
        "sub": "repo:SuperInstance/vera-native:ref:refs/heads/main",
        "repository": "SuperInstance/vera-native",
        "repository_id": "1506285253",
        "ref": "refs/heads/main",
        "event_name": "workflow_dispatch",
        "workflow_ref": "SuperInstance/vera-native/.github/workflows/lab.yml@refs/heads/main",
        "workflow_sha": "a" * 40,
        "iat": 1_000,
        "exp": 1_300,
    }


def run() -> ExperimentResult:
    policy = ClaimPolicy()
    allowed = policy.authorize(valid_claims(), "lab:run", now=1_100)

    renamed = {**valid_claims(), "repository": "attacker/vera-native"}
    renamed_attack = policy.authorize(renamed, "lab:run", now=1_100)
    wrong_id = {**valid_claims(), "repository_id": "1"}
    id_attack = policy.authorize(wrong_id, "lab:run", now=1_100)
    privilege = policy.authorize(valid_claims(), "evidence:write", now=1_100)
    elevated = {**valid_claims(), "environment": "hosted-lab"}
    evidence_allowed = policy.authorize(elevated, "evidence:write", now=1_100)
    expired = policy.authorize(valid_claims(), "lab:run", now=1_301)
    substituted = policy.authorize(
        {**valid_claims(), "workflow_sha": "b" * 40}, "lab:run", now=1_100
    )

    assert allowed.allowed
    assert renamed_attack.allowed  # repository name is deliberately not authoritative
    assert not id_attack.allowed
    assert not privilege.allowed
    assert evidence_allowed.allowed
    assert not expired.allowed
    assert not substituted.allowed

    return ExperimentResult(
        experiment_id="VN-04",
        title="OIDC claims to least-privilege capabilities",
        axes=("github_identity", "capability_policy"),
        hypothesis=(
            "Repository ID, exact workflow identity, event, ref, environment, audience, "
            "and time can fail closed without treating a mutable repository name as authority."
        ),
        falsifier=(
            "A wrong repository ID, expired token, unexpected workflow, or missing "
            "environment receives the requested capability."
        ),
        observations={
            "baseline_allowed": allowed.allowed,
            "mutable_name_change_ignored": renamed_attack.allowed,
            "wrong_repository_id_denied": not id_attack.allowed,
            "ambient_evidence_write_denied": not privilege.allowed,
            "environment_scoped_write_allowed": evidence_allowed.allowed,
            "expired_denied": not expired.allowed,
            "substituted_workflow_revision_denied": not substituted.allowed,
        },
        simulated=(
            "Already-authenticated OIDC claims and a Cloudflare capability decision point.",
        ),
        not_proven=(
            "JWT signature/JWKS validation, actual GitHub claim availability, Cloudflare "
            "Worker verification, vault enforcement, and deployed token exchange.",
        ),
        details={"allowed_receipt": allowed.receipt},
    )

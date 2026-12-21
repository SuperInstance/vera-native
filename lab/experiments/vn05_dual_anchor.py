"""VN-05: hash-chained evidence with a real local git root and object archive."""

from __future__ import annotations

import subprocess
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from lab.canonical import canonical_bytes, digest
from lab.result import ExperimentResult


@dataclass(frozen=True)
class Record:
    sequence: int
    previous: str
    payload: dict[str, Any]
    record_hash: str


class EvidenceChain:
    def __init__(self) -> None:
        self.records: list[Record] = []

    def append(self, payload: dict[str, Any]) -> Record:
        previous = self.records[-1].record_hash if self.records else "0" * 64
        body = {"sequence": len(self.records), "previous": previous, "payload": payload}
        record = Record(**body, record_hash=digest(body))
        self.records.append(record)
        return record

    def root(self) -> dict[str, Any]:
        return {
            "algorithm": "sha256-json-canonical-chain-v1",
            "count": len(self.records),
            "head": self.records[-1].record_hash if self.records else "0" * 64,
        }

    def export(self) -> list[dict[str, Any]]:
        return [record.__dict__ for record in self.records]


def verify(records: list[dict[str, Any]], root: dict[str, Any]) -> bool:
    if len(records) != root["count"]:
        return False
    previous = "0" * 64
    head = previous
    for index, record in enumerate(records):
        body = {
            "sequence": record["sequence"],
            "previous": record["previous"],
            "payload": record["payload"],
        }
        if record["sequence"] != index or record["previous"] != previous:
            return False
        head = digest(body)
        if record["record_hash"] != head:
            return False
        previous = head
    return head == root["head"]


def git_anchor(root: dict[str, Any], archive_digest: str) -> str:
    with tempfile.TemporaryDirectory(prefix="vera-native-anchor-") as directory:
        repo = Path(directory)
        subprocess.run(["git", "init", "-q", str(repo)], check=True)
        subprocess.run(["git", "-C", str(repo), "config", "user.name", "VERA Lab"], check=True)
        subprocess.run(
            ["git", "-C", str(repo), "config", "user.email", "lab@example.invalid"],
            check=True,
        )
        (repo / "evidence-root.json").write_bytes(
            canonical_bytes({"evidence": root, "archive_sha256": archive_digest}) + b"\n"
        )
        subprocess.run(["git", "-C", str(repo), "add", "evidence-root.json"], check=True)
        subprocess.run(
            ["git", "-C", str(repo), "commit", "-q", "-m", "Anchor local experiment root"],
            check=True,
        )
        return subprocess.check_output(
            ["git", "-C", str(repo), "rev-parse", "HEAD"], text=True
        ).strip()


def run() -> ExperimentResult:
    chain = EvidenceChain()
    chain.append({"kind": "contract_accepted", "run": "local-1"})
    chain.append({"kind": "verification", "grade": "scoped_deterministic"})
    chain.append({"kind": "run_completed", "outcome": "passed"})
    exported = chain.export()
    root = chain.root()
    archive = canonical_bytes(exported)
    archive_digest = digest(exported)
    commit = git_anchor(root, archive_digest)

    valid = verify(exported, root)
    tampered = [dict(record) for record in exported]
    tampered[1] = {**tampered[1], "payload": {"kind": "verification", "grade": "universal"}}
    tamper_detected = not verify(tampered, root)
    truncation_detected = not verify(exported[:-1], root)
    wrong_root_detected = not verify(exported, {**root, "head": "f" * 64})

    assert valid and tamper_detected and truncation_detected and wrong_root_detected
    assert len(archive) > 0
    assert len(commit) == 40

    return ExperimentResult(
        experiment_id="VN-05",
        title="Dual git/object evidence anchoring",
        axes=("dual_anchored_evidence", "replay"),
        hypothesis=(
            "A content-addressed archive plus a git-committed root detects local "
            "tampering, truncation, and root substitution without storing the log in git."
        ),
        falsifier="Any modified, truncated, or wrongly rooted chain verifies against the anchor.",
        observations={
            "record_count": root["count"],
            "valid_chain": valid,
            "tamper_detected": tamper_detected,
            "truncation_detected": truncation_detected,
            "wrong_root_detected": wrong_root_detected,
            "real_local_git_commit_created": True,
        },
        simulated=("R2 object persistence and remote GitHub anchor storage",),
        not_proven=(
            "R2 retention/immutability policy, GitHub branch protection, independent "
            "signer authentication, cross-service atomicity, and disaster recovery.",
        ),
        details={
            "root": root,
            "archive_sha256": archive_digest,
            "local_git_commit": commit,
            "note": "A checksum anchor is not an independent signature.",
        },
    )

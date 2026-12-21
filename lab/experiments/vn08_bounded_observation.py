"""VN-08: bounded fleet observation must preserve unknown and failure states."""

from __future__ import annotations

import tempfile
from pathlib import Path
from typing import Any

from lab.canonical import canonical_bytes
from lab.result import ExperimentResult


class ProbeFailure(RuntimeError):
    def __init__(self, category: str) -> None:
        super().__init__(category)
        self.category = category


def bounded_inventory(
    pages: list[list[str] | ProbeFailure], page_cap: int
) -> dict[str, Any]:
    measured: list[dict[str, Any]] = []
    pages_read = 0
    for page in pages[:page_cap]:
        if isinstance(page, ProbeFailure):
            # Never translate rate limiting or authorization into an empty fleet.
            raise page
        pages_read += 1
        for name in page:
            measured.append(
                {
                    "name": name,
                    "state": "MEASURED",
                    "evidence": {
                        "source": "synthetic_page",
                        "page": pages_read,
                        "probe": "repository_metadata",
                    },
                }
            )
    cap_reached = len(pages) > page_cap
    consumed_names = {item["name"] for item in measured}
    all_names = [name for page in pages if isinstance(page, list) for name in page]
    unmeasured = [
        {"name": name, "state": "UNMEASURED", "evidence": None}
        for name in all_names
        if name not in consumed_names
    ]
    return {
        "page_count": pages_read,
        "page_cap": page_cap,
        "cap_reached": cap_reached,
        "inventory_complete": not cap_reached,
        "repositories": measured + unmeasured,
    }


def write_last(target: Path, pages: list[list[str] | ProbeFailure], cap: int) -> dict[str, Any]:
    result = bounded_inventory(pages, cap)  # abort before touching existing output
    encoded = canonical_bytes(result) + b"\n"
    temporary = target.with_suffix(".tmp")
    temporary.write_bytes(encoded)
    temporary.replace(target)
    return result


def run() -> ExperimentResult:
    pages: list[list[str] | ProbeFailure] = [["alpha", "beta"], ["gamma"], ["delta"]]
    bounded = bounded_inventory(pages, page_cap=2)
    complete = bounded_inventory(pages[:2], page_cap=3)
    with tempfile.TemporaryDirectory(prefix="vera-native-atlas-") as directory:
        output = Path(directory) / "atlas.json"
        output.write_bytes(b"prior-known-good-output\n")
        failure = ProbeFailure("rate_limit")
        failed = False
        try:
            write_last(output, [["alpha"], failure], cap=3)
        except ProbeFailure as error:
            failed = error.category == "rate_limit"
        output_preserved = output.read_bytes() == b"prior-known-good-output\n"

    assert failed and output_preserved
    assert bounded["page_count"] == 2 and bounded["cap_reached"]
    assert [item["state"] for item in bounded["repositories"]] == [
        "MEASURED",
        "MEASURED",
        "MEASURED",
        "UNMEASURED",
    ]
    assert complete["inventory_complete"] and complete["page_count"] == 2

    return ExperimentResult(
        experiment_id="VN-08",
        title="Bounded observation with explicit UNMEASURED state",
        axes=("fleet_observation", "github_automation"),
        hypothesis=(
            "A page receipt and write-last output preserve coverage truth; probe failures "
            "abort rather than becoming zero repositories or zero workflows."
        ),
        falsifier=(
            "A capped result claims completeness, an unprobed repository becomes MEASURED, "
            "or a failed probe replaces the prior output."
        ),
        observations={
            "bounded_page_count": bounded["page_count"],
            "cap_reached": bounded["cap_reached"],
            "states": [item["state"] for item in bounded["repositories"]],
            "rate_limit_preserved_prior_output": output_preserved,
            "complete_inventory_page_count": complete["page_count"],
        },
        simulated=("GitHub pagination, API failures, and generated-atlas output storage."),
        not_proven=(
            "Real GitHub rate limits, link-header pagination, installation-token "
            "permissions, scheduled Actions concurrency, and organization-wide visibility.",
        ),
    )

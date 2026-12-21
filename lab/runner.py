"""Dependency-free runner for independent local experiments."""

from __future__ import annotations

import argparse
import importlib
import platform
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from lab.canonical import canonical_bytes

EXPERIMENTS = (
    "vn01_idempotency",
    "vn02_lease_generation",
    "vn03_workflow_recovery",
    "vn04_oidc_policy",
    "vn05_dual_anchor",
    "vn06_scoped_verifier",
    "vn07_memory_rehydration",
    "vn08_bounded_observation",
    "vn09_value_routing",
)



def safe_run(module_name: str) -> dict[str, Any]:
    module = importlib.import_module(f"lab.experiments.{module_name}")
    try:
        return module.run().as_dict()
    except Exception as error:  # a failed probe must become visible lab evidence
        prefix = module_name.split("_")[0]
        return {
            "experiment_id": f"{prefix[:2].upper()}-{prefix[2:]}",
            "title": module_name,
            "axes": [],
            "hypothesis": "not reached",
            "falsifier": "not reached",
            "local_status": "failed",
            "hosted_status": "not_run",
            "evidence_origin": "local_execution_failure",
            "observations": {},
            "simulated": [],
            "not_proven": ["Experiment did not complete; inspect the local error."],
            "details": {"error_type": type(error).__name__, "error": str(error)},
        }


def build_report(results: list[dict[str, Any]]) -> dict[str, Any]:
    return {
        "schema_version": "vera-native.lab-report.v1",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "repository": "SuperInstance/vera-native",
        "scope": "local_laboratory",
        "architecture_selected": False,
        "cloudflare_deployment_observed": False,
        "github_hosted_run_observed": False,
        "overall_status": (
            "passed" if all(item["local_status"] == "passed" for item in results) else "failed"
        ),
        "environment": {"python": platform.python_version(), "platform": platform.platform()},
        "experiment_count": len(results),
        "experiments": results,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run the VERA Native idea laboratory")
    parser.add_argument("--list", action="store_true", help="list experiment module names")
    parser.add_argument("--experiment", action="append", help="run only an experiment ID")
    parser.add_argument("--report", type=Path, help="write a machine-readable JSON report")
    args = parser.parse_args(argv)
    if args.list:
        for name in EXPERIMENTS:
            print(name)
        return 0

    selected = set(args.experiment) if args.experiment else None
    results = [safe_run(name) for name in EXPERIMENTS]
    if selected is not None:
        available = {result["experiment_id"] for result in results}
        unknown = selected - available
        if unknown:
            parser.error(f"unknown experiment IDs: {', '.join(sorted(unknown))}")
        results = [result for result in results if result["experiment_id"] in selected]

    for result in results:
        marker = "PASS" if result["local_status"] == "passed" else "FAIL"
        print(f"[{marker}] {result['experiment_id']}: {result['title']} (local; hosted not run)")
    report = build_report(results)
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_bytes(canonical_bytes(report) + b"\n")
        print(f"Report: {args.report}")
    print(
        f"Local laboratory: {report['overall_status']} — "
        f"{report['experiment_count']} experiment(s); no hosted success claimed."
    )
    return 0 if report["overall_status"] == "passed" else 1


if __name__ == "__main__":
    sys.exit(main())

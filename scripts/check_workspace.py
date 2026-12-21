#!/usr/bin/env python3
"""Validate report scope and local Markdown links without third-party packages."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]


def validate_report(report: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    if report.get("schema_version") != "vera-native.lab-report.v1":
        errors.append("unexpected report schema")
    for key in (
        "architecture_selected",
        "cloudflare_deployment_observed",
        "github_hosted_run_observed",
    ):
        if report.get(key) is not False:
            errors.append(f"{key} must remain false in a local report")
    experiments = report.get("experiments", [])
    if report.get("experiment_count") != len(experiments) or not experiments:
        errors.append("experiment count does not match a non-empty result list")
    identifiers = [item.get("experiment_id") for item in experiments]
    if len(identifiers) != len(set(identifiers)):
        errors.append("duplicate experiment IDs")
    for item in experiments:
        identifier = item.get("experiment_id", "unknown")
        if not re.fullmatch(r"VN-[0-9]{2}", identifier):
            errors.append(f"invalid experiment ID: {identifier}")
        if item.get("hosted_status") != "not_run":
            errors.append(f"{identifier}: local report contains a hosted status")
        if not item.get("falsifier") or not item.get("hypothesis"):
            errors.append(f"{identifier}: missing hypothesis or falsifier")
        if not item.get("not_proven"):
            errors.append(f"{identifier}: missing explicit not_proven boundary")
    expected = "passed" if all(item.get("local_status") == "passed" for item in experiments) else "failed"
    if report.get("overall_status") != expected:
        errors.append("overall status does not match experiment statuses")
    return errors


def check_markdown_links() -> list[str]:
    errors: list[str] = []
    documents = [ROOT / "README.md", *ROOT.glob("docs/**/*.md")]
    for document in documents:
        text = document.read_text(encoding="utf-8")
        for target in re.findall(r"(?<!!)\[[^]]+\]\(([^)]+)\)", text):
            target = target.split()[0].strip("<>")
            if target.startswith(("https://", "http://", "mailto:", "#")):
                continue
            path_text = target.split("#", 1)[0]
            if not path_text:
                continue
            if not (document.parent / path_text).resolve().exists():
                errors.append(f"{document.relative_to(ROOT)}: broken local link {target}")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--report", type=Path, default=ROOT / "reports/local-latest.json")
    args = parser.parse_args()
    report = json.loads(args.report.read_text(encoding="utf-8"))
    errors = validate_report(report) + check_markdown_links()
    for error in errors:
        print(f"ERROR: {error}")
    if errors:
        return 1
    print(f"Workspace checks passed: {report['experiment_count']} experiments; local links resolve.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

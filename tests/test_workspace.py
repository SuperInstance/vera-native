from __future__ import annotations

import math
import unittest

from lab.canonical import canonical_bytes, digest
from lab.result import ExperimentResult
from lab.runner import EXPERIMENTS, build_report, safe_run
from scripts.check_workspace import validate_report


class WorkspaceTests(unittest.TestCase):
    def test_every_registered_probe_completes_with_explicit_boundaries(self) -> None:
        results = [safe_run(name) for name in EXPERIMENTS]
        self.assertEqual(len(results), 9)
        self.assertEqual(len({item["experiment_id"] for item in results}), 9)
        for result in results:
            with self.subTest(experiment=result["experiment_id"]):
                self.assertEqual(result["local_status"], "passed", result["details"])
                self.assertEqual(result["hosted_status"], "not_run")
                self.assertTrue(result["not_proven"])
                self.assertTrue(result["falsifier"])

    def test_report_cannot_claim_hosted_or_selected_architecture(self) -> None:
        report = build_report([safe_run(EXPERIMENTS[0])])
        self.assertEqual(validate_report(report), [])
        self.assertFalse(report["architecture_selected"])
        self.assertFalse(report["cloudflare_deployment_observed"])
        self.assertFalse(report["github_hosted_run_observed"])

    def test_canonicalization_rejects_non_finite_numbers(self) -> None:
        for number in (math.nan, math.inf, -math.inf):
            with self.subTest(number=number), self.assertRaises(ValueError):
                canonical_bytes({"number": number})

    def test_canonical_digest_is_key_order_independent(self) -> None:
        self.assertEqual(digest({"a": 1, "b": 2}), digest({"b": 2, "a": 1}))

    def test_result_rejects_bare_string_list_fields(self) -> None:
        with self.assertRaises(TypeError):
            ExperimentResult(
                experiment_id="VN-99",
                title="bad fixture",
                axes=(),
                hypothesis="test",
                falsifier="test",
                observations={},
                simulated="not-a-tuple",
            )


if __name__ == "__main__":
    unittest.main()

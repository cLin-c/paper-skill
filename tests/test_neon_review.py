import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from tools.neon_review import assess, paired


ROOT = Path(__file__).resolve().parents[1]
SAMPLE = ROOT / "examples" / "neon-review.synthetic.json"


class NeonReviewTest(unittest.TestCase):
    def setUp(self):
        self.data = json.loads(SAMPLE.read_text(encoding="utf-8"))

    def complete_negative_trial(self):
        self.data["peers"][2]["value"] = ["B", "A"]
        self.data["evidence"].append({
            "id": "E4", "version": "v1", "source": "synthetic:ablation row 2", "verified": True,
        })
        self.data["runs"].append({
            "id": "T2", "issue": "Q3", "version": "v1", "command": "example-only",
            "config": "fixed split-A and index, seed 7", "status": "COMPLETE",
            "result": "no improvement", "artifact": "E4",
        })
        self.data["issues"][2]["closure"] = {
            "version": "v1", "change": "Withdrew causal claim after negative control.",
            "checked_by": ["codex", "neon"], "evidence": ["E4"], "run": "T2",
        }

    def test_example_separates_merit_evidence_and_position_effects(self):
        report = assess(self.data)
        self.assertEqual(report["matched"], 2)
        self.assertEqual(report["peers"]["P1"]["value"], "STRONGER")
        self.assertEqual(report["peers"]["P1"]["evidence"], "WEAKER")
        self.assertEqual(report["peers"]["P2"]["status"], "CONTEXT_ONLY")
        self.assertEqual(report["peers"]["P3"]["value"], "UNSTABLE")
        self.assertEqual(report["blockers"], ["Q3"])
        self.assertEqual(report["actions"], {
            "Q1": "DISMISSED", "Q2": "CLOSED", "Q3": "NEEDS_EXPERIMENT",
        })

    def test_unverified_out_of_scope_and_duplicate_peers(self):
        peer = self.data["peers"][0]
        self.data["peers"] += [dict(peer, id="P4"), dict(peer, id="P5", verified=False),
                               dict(peer, id="P6", task="另一任务")]
        report = assess(self.data)
        self.assertEqual([report["peers"][p]["status"] for p in ("P4", "P5", "P6")],
                         ["DUPLICATE", "UNVERIFIED", "OUT_OF_SCOPE"])
        self.assertEqual(report["matched"], 2)
        self.assertEqual(paired(["A", "?"]), "INSUFFICIENT")

    def test_unsubstantiated_dismissal_is_escalated(self):
        self.data["evidence"][0]["verified"] = False
        self.assertEqual(assess(self.data)["actions"]["Q1"], "AUTHOR_INPUT_NEEDED")

    def test_no_automatic_execution_and_finite_stops(self):
        for change, expected in [
            ({"scope": "review"}, "STOP_REPORT_ONLY"),
            ({"scope": "revise"}, "STOP_NEEDS_INPUT"),
            ({"cycle": 2, "changed": False}, "STOP_NO_CHANGE"),
            ({"cycle": 3}, "STOP_LIMIT"),
        ]:
            with self.subTest(change=change):
                self.assertEqual(assess(dict(self.data, **change))["next"], expected)

    def test_negative_result_can_resolve_a_corrected_claim(self):
        self.complete_negative_trial()
        report = assess(self.data)
        self.assertEqual(report["next"], "REVIEW_COMPLETE")
        self.assertEqual(report["pending"], [])
        self.assertTrue(report["synthetic"])

    def test_pilot_failure_or_plan_is_not_an_experiment_result(self):
        self.complete_negative_trial()
        for status in ("PILOT", "FAILED", "PLANNED"):
            with self.subTest(status=status):
                self.data["runs"][-1]["status"] = status
                self.assertEqual(assess(self.data)["actions"]["Q3"], "NEEDS_EXPERIMENT")

    def test_completed_run_cannot_close_an_unrelated_claim(self):
        self.complete_negative_trial()
        for change in ({"evidence": ["E1"]}, {"run": "T1"}, {"version": "old"},
                       {"checked_by": ["codex", "codex"]}):
            with self.subTest(change=change):
                data = copy.deepcopy(self.data)
                data["issues"][2]["closure"].update(change)
                self.assertEqual(assess(data)["actions"]["Q3"], "RECHECK")

    def test_refusal_or_stale_review_is_not_a_second_report(self):
        self.complete_negative_trial()
        for change in ({"status": "REFUSED"}, {"version": "old"}):
            data = copy.deepcopy(self.data)
            data["reports"]["neon"].update(change)
            report = assess(data)
            self.assertEqual(report["missing_reports"], ["neon"])
            self.assertEqual(report["next"], "STOP_INCOMPLETE_REVIEW")
            self.assertIn("Q3", report["blockers"])

    def test_snapshot_change_invalidates_previous_evidence(self):
        self.complete_negative_trial()
        self.data["version"] = "v2"
        self.assertEqual(assess(self.data)["actions"]["Q1"], "AUTHOR_INPUT_NEEDED")
        self.assertEqual(assess(self.data)["actions"]["Q3"], "NEEDS_EXPERIMENT")
        self.assertEqual(assess(self.data)["peers"]["P1"]["status"], "NEEDS_REVIEW")

    def test_reported_result_needs_verification_even_after_author_check(self):
        self.data["runs"].append({"id": "T2", "issue": "Q3", "status": "REPORTED",
                                  "version": "v1", "result": "0.68 in both arms"})
        self.data["issues"][2]["author_note"] = "I withdrew the causal claim."
        report = assess(self.data)
        self.assertEqual(report["actions"]["Q3"], "VERIFY_RUN")
        self.assertEqual(report["next"], "STOP_NEEDS_INPUT")
        self.assertEqual(report["blockers"], ["Q3"])

    def test_older_experiment_survives_reclassification(self):
        revised = copy.deepcopy(self.data)
        revised["issues"][2].update(previous_decision="EXPERIMENT", decision="AUTHOR")
        report = assess(revised, previous=self.data)
        self.assertEqual(report["actions"]["Q3"], "AUTHOR_INPUT_NEEDED")
        self.assertEqual(report["blockers"], ["Q3"])

    def test_previous_ledger_detects_dropped_concerns_and_silent_reversals(self):
        revised = copy.deepcopy(self.data)
        revised["issues"].pop()
        revised["runs"] = []
        with self.assertRaisesRegex(ValueError, "Q3"):
            assess(revised, previous=self.data)
        revised = copy.deepcopy(self.data)
        revised["issues"][0]["decision"] = "FIX"
        with self.assertRaisesRegex(ValueError, "previous_decision"):
            assess(revised, previous=self.data)

    def test_no_comparable_papers_cannot_produce_full_clearance(self):
        self.complete_negative_trial()
        self.data["peers"] = []
        self.assertEqual(assess(self.data)["next"], "STOP_LIMITED_COMPARISON")

    def test_malformed_references_rejected(self):
        for update in ({"id": "Q2"}, {"basis": ["missing"]}, {"decision": "AUTO_APPROVE"}):
            data = copy.deepcopy(self.data)
            data["issues"][0].update(update)
            with self.subTest(update=update), self.assertRaises(ValueError):
                assess(data)

    def test_cli_strict_exit_codes_and_read_only_input(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "review.json"
            self.complete_negative_trial()
            for text, expected in ((SAMPLE.read_text(encoding="utf-8"), 1),
                                   (json.dumps(self.data), 0), ('{"x":1,"x":2}', 2)):
                path.write_text(text, encoding="utf-8")
                result = subprocess.run([sys.executable, "-X", "utf8", str(ROOT / "tools/neon_review.py"),
                                         str(path), "--strict"], capture_output=True, timeout=10)
                self.assertEqual(result.returncode, expected, result.stderr)
                self.assertEqual(path.read_text(encoding="utf-8"), text)


if __name__ == "__main__":
    unittest.main()

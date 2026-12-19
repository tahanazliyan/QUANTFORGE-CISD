import importlib.util
import unittest
from pathlib import Path

MODULE_PATH = Path(__file__).with_name("render_progress.py")
SPEC = importlib.util.spec_from_file_location("render_progress", MODULE_PATH)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)

def sample_model():
    return {
        "model_version": "0.1.0",
        "metric_name": "Engineering Roadmap Completion Index",
        "metric_name_fa": "Engineering Roadmap Completion Index",
        "source_snapshot_commit": "c" * 40,
        "stages": [
            {"id": "A", "name_fa": "Stage A", "weight": 60, "gates": [
                {"id": "A-1", "weight": 50, "status": "VALIDATED", "evidence": [
                    {"tested_commit": "a" * 40, "source": "validation-report.md", "marker": "VALIDATION_PASSED"}]},
                {"id": "A-2", "weight": 50, "status": "IN_PROGRESS", "evidence": []}]},
            {"id": "B", "name_fa": "Stage B", "weight": 40, "gates": [
                {"id": "B-1", "weight": 100, "status": "BLOCKED", "evidence": []}]}
        ]
    }

class ProgressModelTests(unittest.TestCase):
    def test_only_validated_gate_weight_earns_credit(self):
        result = MODULE.calculate(sample_model())
        self.assertAlmostEqual(result["overall"], 30.0)
        self.assertEqual(result["stages"]["A"]["percent"], 50)
        self.assertEqual(result["stages"]["B"]["percent"], 0)

    def test_validated_gate_requires_commit_specific_evidence(self):
        model = sample_model()
        model["stages"][0]["gates"][0]["evidence"] = []
        with self.assertRaises(ValueError):
            MODULE.validate_model(model)

    def test_gate_weights_must_sum_to_100_per_stage(self):
        model = sample_model()
        model["stages"][0]["gates"][0]["weight"] = 40
        with self.assertRaises(ValueError):
            MODULE.validate_model(model)

    def test_invalid_status_is_rejected(self):
        model = sample_model()
        model["stages"][1]["gates"][0]["status"] = "DONE"
        with self.assertRaises(ValueError):
            MODULE.validate_model(model)

    def test_downstream_stage_cannot_validate_before_dependency(self):
        model = sample_model()
        model["stages"][1]["depends_on"] = ["A"]
        model["stages"][1]["gates"][0]["status"] = "VALIDATED"
        model["stages"][1]["gates"][0]["evidence"] = [{
            "tested_commit": "b" * 40,
            "source": "later-report.md",
            "marker": "LATER_GATE_PASSED"
        }]
        with self.assertRaises(ValueError):
            MODULE.validate_model(model)

    def test_readme_block_has_generated_markers(self):
        block = MODULE.render_block(sample_model())
        self.assertIn(MODULE.BEGIN, block)
        self.assertIn(MODULE.END, block)
        self.assertIn("30.0%", block)

if __name__ == "__main__":
    unittest.main()

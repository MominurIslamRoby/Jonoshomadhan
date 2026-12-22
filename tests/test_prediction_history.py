import json
import tempfile
import unittest
from pathlib import Path

from ml_module.prediction_history import PredictionHistory


class PredictionHistoryValidationTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)
        self.history_path = Path(self.temp_dir.name) / "history.json"
        self.history = PredictionHistory(self.history_path)

    def test_rejects_non_object_record_without_overwriting_history(self):
        malformed_records = [{"id": "valid-record"}, "not-an-object"]
        self.history_path.write_text(
            json.dumps(malformed_records), encoding="utf-8"
        )

        with self.assertRaisesRegex(
            RuntimeError, "record at index 1 must be a JSON object"
        ):
            self.history.record_prediction("Blocked drain", "Sanitation")

        self.assertEqual(
            json.loads(self.history_path.read_text(encoding="utf-8")),
            malformed_records,
        )

    def test_rejects_non_string_actions_with_value_error(self):
        record_id = self.history.record_prediction(
            "Blocked drain", "Sanitation", 78.5
        )

        for action in (None, 1, [], {}):
            with self.subTest(action=action):
                with self.assertRaisesRegex(ValueError, "Unsupported prediction action"):
                    self.history.update_prediction(record_id, action)

    def test_accepts_a_list_of_object_records(self):
        expected = [{"id": "record-1", "action": "pending", "timestamp": "2026-01-01"}]
        self.history_path.write_text(json.dumps(expected), encoding="utf-8")

        self.assertEqual(self.history.get_records(), expected)
        self.assertEqual(self.history.get_summary()["total"], 1)

    def test_accepts_valid_confidence_percentage(self):
        self.history.record_prediction("Blocked drain", "Sanitation", 78.5)

        record = self.history.get_records()[0]
        self.assertEqual(record["confidence"], 78.5)

    def test_accepts_missing_confidence(self):
        self.history.record_prediction("Blocked drain", "Sanitation")

        self.assertIsNone(self.history.get_records()[0]["confidence"])

    def test_rejects_confidence_outside_percentage_range(self):
        for confidence in (-0.1, 100.1):
            with self.subTest(confidence=confidence):
                with self.assertRaisesRegex(ValueError, "between 0 and 100"):
                    self.history.record_prediction(
                        "Blocked drain", "Sanitation", confidence
                    )

    def test_rejects_non_numeric_or_non_finite_confidence(self):
        for confidence in ("high", True, float("nan"), float("inf")):
            with self.subTest(confidence=confidence):
                with self.assertRaisesRegex(ValueError, "finite number"):
                    self.history.record_prediction(
                        "Blocked drain", "Sanitation", confidence
                    )


if __name__ == "__main__":
    unittest.main()

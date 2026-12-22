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

    def test_accepts_a_list_of_object_records(self):
        expected = [{"id": "record-1", "action": "pending", "timestamp": "2026-01-01"}]
        self.history_path.write_text(json.dumps(expected), encoding="utf-8")

        self.assertEqual(self.history.get_records(), expected)
        self.assertEqual(self.history.get_summary()["total"], 1)


if __name__ == "__main__":
    unittest.main()

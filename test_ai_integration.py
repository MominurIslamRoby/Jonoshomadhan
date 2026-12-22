"""Offline QA checks for Jonoshomadhan AI prediction and history modules.

Run from the project root with: python test_ai_integration.py
These tests use temporary files and mocked model loading; they do not modify
project data/issues.json or data/ai_prediction_history.json.
"""
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

BASE = Path(__file__).resolve().parent


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


history_module = load_module("prediction_history_under_test", BASE / "ml_module" / "prediction_history.py")
service_module = load_module("prediction_service_under_test", BASE / "ml_module" / "prediction_service.py")
PredictionHistory = history_module.PredictionHistory
PredictionService = service_module.PredictionService


class FakeModel:
    def __init__(self):
        self.load_count = 0
        self.predict_calls = []
        self.proba_calls = []

    def predict(self, values):
        self.predict_calls.append(values)
        return ["Drainage"]

    def predict_proba(self, values):
        self.proba_calls.append(values)
        return [[0.10, 0.845, 0.055]]


class PredictionHistoryTests(unittest.TestCase):
    def test_create_update_summary_and_persistence(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "nested" / "history.json"
            history = PredictionHistory(path)
            rid = history.record_prediction("Water is overflowing from drain", "Drainage", 84.5)
            self.assertTrue(history.update_prediction(rid, "accepted", "Drainage", submitted=True))
            record = history.get_records()[0]
            self.assertEqual(record["confidence"], 84.5)
            self.assertEqual(record["action"], "accepted")
            self.assertEqual(record["selected_category"], "Drainage")
            self.assertTrue(record["submitted"])
            self.assertEqual(history.get_summary(), {
                "total": 1, "accepted": 1, "changed": 0,
                "ignored": 0, "pending": 0, "submitted": 1,
            })
            reloaded = PredictionHistory(path)
            self.assertEqual(reloaded.get_summary()["total"], 1)

    def test_all_actions_and_unknown_id(self):
        with tempfile.TemporaryDirectory() as tmp:
            history = PredictionHistory(Path(tmp) / "history.json")
            ids = [history.record_prediction(f"Complaint {i}", "Drainage") for i in range(4)]
            for rid, action in zip(ids, ("accepted", "changed", "ignored", "pending")):
                self.assertTrue(history.update_prediction(rid, action))
            self.assertFalse(history.update_prediction("missing-id", "accepted"))
            self.assertEqual(history.get_summary()["total"], 4)
            self.assertEqual(history.get_summary()["accepted"], 1)
            self.assertEqual(history.get_summary()["changed"], 1)
            self.assertEqual(history.get_summary()["ignored"], 1)
            self.assertEqual(history.get_summary()["pending"], 1)

    def test_rejects_invalid_action(self):
        with tempfile.TemporaryDirectory() as tmp:
            history = PredictionHistory(Path(tmp) / "history.json")
            rid = history.record_prediction("Complaint", "Drainage")
            with self.assertRaises(ValueError):
                history.update_prediction(rid, "invalid")

    def test_corrupt_json_fails_clearly(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "history.json"
            path.write_text("{bad json", encoding="utf-8")
            with self.assertRaises(RuntimeError):
                PredictionHistory(path).get_records()

    def test_non_list_json_fails_without_treating_history_as_empty(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "history.json"
            path.write_text('{"unexpected": "object"}', encoding="utf-8")
            with self.assertRaisesRegex(RuntimeError, "must contain a JSON list"):
                PredictionHistory(path).get_records()


class PredictionServiceTests(unittest.TestCase):
    def test_empty_and_non_string_inputs_are_rejected(self):
        service = PredictionService()
        self.assertIsNone(service.predict_category_with_confidence("   "))
        self.assertIsNone(service.predict_category_with_confidence(None))
        self.assertIsNone(service.predict_category_with_confidence(123))

    def test_prediction_confidence_and_backward_compatibility(self):
        service = PredictionService()
        fake = FakeModel()
        with patch.object(service, "load_model", return_value=True):
            service.model = fake
            result = service.predict_category_with_confidence("  Water is overflowing  ")
            self.assertEqual(result, {"category": "Drainage", "confidence": 84.5})
            self.assertEqual(service.predict_category("Water is overflowing"), "Drainage")
        self.assertEqual(fake.predict_calls[0], ["Water is overflowing"])

    def test_model_load_failure_returns_none(self):
        service = PredictionService()
        with patch.object(service, "load_model", return_value=False):
            self.assertIsNone(service.predict_category_with_confidence("Drain is blocked"))


if __name__ == "__main__":
    suite = unittest.defaultTestLoader.loadTestsFromModule(__import__(__name__))
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    raise SystemExit(0 if result.wasSuccessful() else 1)

"""Persistent, lightweight history for AI-assisted complaint categorization."""

import json
import math
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4


class PredictionHistory:
    """Stores AI predictions separately from the application's issue records."""

    def __init__(self, file_path=None):
        project_root = Path(__file__).resolve().parent.parent
        self.file_path = Path(file_path) if file_path else (
            project_root / "data" / "ai_prediction_history.json"
        )

    def _read_records(self):
        if not self.file_path.exists():
            return []
        try:
            with self.file_path.open("r", encoding="utf-8") as file:
                records = json.load(file)
            if not isinstance(records, list):
                raise RuntimeError(
                    "Could not read AI prediction history: "
                    "history file must contain a JSON list."
                )
            for index, record in enumerate(records):
                if not isinstance(record, dict):
                    raise RuntimeError(
                        "Could not read AI prediction history: "
                        f"record at index {index} must be a JSON object."
                    )
            return records
        except (OSError, json.JSONDecodeError) as error:
            raise RuntimeError(
                f"Could not read AI prediction history: {error}"
            ) from error

    def _write_records(self, records):
        self.file_path.parent.mkdir(parents=True, exist_ok=True)
        temporary_path = self.file_path.with_suffix(".tmp")
        with temporary_path.open("w", encoding="utf-8") as file:
            json.dump(records, file, ensure_ascii=False, indent=2)
        temporary_path.replace(self.file_path)

    @staticmethod
    def _validate_confidence(confidence):
        """Accept an optional finite confidence percentage between 0 and 100."""
        if confidence is None:
            return
        if (
            isinstance(confidence, bool)
            or not isinstance(confidence, (int, float))
            or not math.isfinite(confidence)
            or not 0 <= confidence <= 100
        ):
            raise ValueError(
                "Confidence must be a finite number between 0 and 100, "
                "or None when unavailable."
            )

    def record_prediction(self, description, predicted_category, confidence=None):
        self._validate_confidence(confidence)
        record_id = str(uuid4())
        records = self._read_records()
        records.append({
            "id": record_id,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "description": description,
            "predicted_category": predicted_category,
            "confidence": confidence,
            "selected_category": None,
            "action": "pending",
            "submitted": False,
        })
        self._write_records(records)
        return record_id

    def update_prediction(
        self, record_id, action, selected_category=None, submitted=False
    ):
        if not isinstance(action, str) or action not in {
            "pending", "accepted", "changed", "ignored"
        }:
            raise ValueError("Unsupported prediction action.")
        records = self._read_records()
        for record in records:
            if record.get("id") == record_id:
                record["action"] = action
                record["selected_category"] = selected_category
                record["submitted"] = bool(submitted)
                record["updated_at"] = datetime.now(timezone.utc).isoformat()
                self._write_records(records)
                return True
        return False

    def get_records(self):
        """Return prediction records newest first without modifying the file."""
        records = self._read_records()
        return sorted(
            records,
            key=lambda item: item.get("timestamp", ""),
            reverse=True
        )

    def get_summary(self):
        records = self._read_records()
        return {
            "total": len(records),
            "accepted": sum(1 for item in records if item.get("action") == "accepted"),
            "changed": sum(1 for item in records if item.get("action") == "changed"),
            "ignored": sum(1 for item in records if item.get("action") == "ignored"),
            "pending": sum(1 for item in records if item.get("action") == "pending"),
            "submitted": sum(1 for item in records if item.get("submitted") is True),
        }

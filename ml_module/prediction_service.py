import joblib
from pathlib import Path

# Locate the ML module directory
CURRENT_FOLDER = Path(__file__).resolve().parent

# Locate the saved Random Forest model
MODEL_PATH = CURRENT_FOLDER / "models" / "random_forest.joblib"


class PredictionService:
    def __init__(self):
        self.model = None

    def load_model(self):
        """Load the previously trained ML model once."""
        if self.model is not None:
            return True

        if not MODEL_PATH.exists():
            print("ML model file not found:", MODEL_PATH)
            return False

        try:
            self.model = joblib.load(MODEL_PATH)
            print("ML prediction model loaded successfully!")
            return True
        except Exception as error:
            print("Error loading ML model:", error)
            self.model = None
            return False

    def predict_category_with_confidence(self, description):
        """
        Predict a complaint category and, when supported by the model,
        return its highest class probability as a confidence percentage.

        Returns:
            dict: {"category": str, "confidence": float | None}
            or None if the input/model/prediction is unavailable.
        """
        if not isinstance(description, str) or not description.strip():
            return None

        if not self.load_model():
            return None

        try:
            cleaned_description = description.strip()
            prediction = self.model.predict([cleaned_description])[0]

            confidence = None
            if hasattr(self.model, "predict_proba"):
                probabilities = self.model.predict_proba([cleaned_description])[0]
                confidence = round(float(max(probabilities)) * 100, 2)

            return {
                "category": prediction,
                "confidence": confidence,
            }

        except Exception as error:
            print("Prediction error:", error)
            return None

    def predict_category(self, description):
        """
        Backward-compatible method: return only the predicted category.
        Existing interface code can continue using this method unchanged.
        """
        result = self.predict_category_with_confidence(description)
        if result is None:
            return None
        return result["category"]


if __name__ == "__main__":
    predictor = PredictionService()

    test_description = (
        "Garbage has not been collected "
        "from our residential area."
    )

    result = predictor.predict_category_with_confidence(test_description)

    print("\nComplaint:", test_description)
    if result is None:
        print("Prediction unavailable.")
    else:
        print("Predicted Category:", result["category"])
        if result["confidence"] is None:
            print("Confidence: Not available for this model.")
        else:
            print("Confidence:", f"{result['confidence']:.2f}%")

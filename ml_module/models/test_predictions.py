
import joblib
from pathlib import Path


# Locate ML module directory
CURRENT_FOLDER = Path(__file__).resolve().parents[1]

# Load saved Random Forest model
MODEL_PATH = CURRENT_FOLDER / "models" / "random_forest.joblib"


def test_predictions():

    # Check whether model exists
    if not MODEL_PATH.exists():
        print("Error: Trained model not found!")
        return

    # Load the trained model
    model = joblib.load(MODEL_PATH)

    print("=" * 60)
    print("JONOSHOMADHAN - COMPLAINT CATEGORY PREDICTION")
    print("=" * 60)

    # New complaint descriptions
    complaints = [
        "Garbage is piling up beside our residential area.",
        "The road has several large potholes.",
        "Rainwater is accumulating because the drain is blocked.",
        "Street lights are not working at night.",
        "There are no public benches in the park."
    ]

    # Predict category for each complaint
    for index, complaint in enumerate(complaints, start=1):

        prediction = model.predict([complaint])[0]

        print(f"\nComplaint {index}:")
        print("Description:", complaint)
        print("Predicted Category:", prediction)

        print("-" * 60)

    print("\nPrediction testing completed!")


if __name__ == "__main__":
    test_predictions()

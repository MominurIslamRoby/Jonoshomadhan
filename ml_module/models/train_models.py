
import pandas as pd
import joblib

from pathlib import Path

from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer

from sklearn.naive_bayes import MultinomialNB
from sklearn.linear_model import LogisticRegression
from sklearn.svm import LinearSVC
from sklearn.ensemble import RandomForestClassifier

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    classification_report,
    confusion_matrix
)


# ==========================================================
# PROJECT PATHS
# ==========================================================

# Locate ML module directory
CURRENT_FOLDER = Path(__file__).resolve().parents[1]

# Dataset paths
TRAIN_PATH = CURRENT_FOLDER / "dataset" / "train.csv"
TEST_PATH = CURRENT_FOLDER / "dataset" / "test.csv"

# Model and evaluation directories
MODEL_DIR = CURRENT_FOLDER / "models"
EVALUATION_DIR = CURRENT_FOLDER / "evaluation"

# Create directories if they do not exist
MODEL_DIR.mkdir(parents=True, exist_ok=True)
EVALUATION_DIR.mkdir(parents=True, exist_ok=True)


# ==========================================================
# MAIN MODEL TRAINING FUNCTION
# ==========================================================

def train_models():

    # Load training and testing datasets
    train_df = pd.read_csv(TRAIN_PATH)
    test_df = pd.read_csv(TEST_PATH)

    # Check required columns
    required_columns = {"description", "category"}

    if not required_columns.issubset(train_df.columns):
        raise ValueError("Training dataset is missing required columns.")

    if not required_columns.issubset(test_df.columns):
        raise ValueError("Testing dataset is missing required columns.")

    # Separate input features and target labels
    X_train = train_df["description"]
    y_train = train_df["category"]

    X_test = test_df["description"]
    y_test = test_df["category"]

    # Define category labels in a consistent order
    category_labels = sorted(y_train.unique())

    # Define four ML algorithms
    models = {

        "Naive Bayes": MultinomialNB(),

        "Logistic Regression": LogisticRegression(
            max_iter=1000,
            random_state=42
        ),

        "Linear SVM": LinearSVC(
            random_state=42
        ),

        "Random Forest": RandomForestClassifier(
            n_estimators=200,
            random_state=42
        )
    }

    # Store trained models and evaluation results
    trained_models = {}
    results = []

    print("=" * 60)
    print("JONOSHOMADHAN - MACHINE LEARNING MODEL TRAINING")
    print("=" * 60)

    print("\nTraining records:", len(X_train))
    print("Testing records:", len(X_test))
    print("Number of categories:", len(category_labels))

    # ======================================================
    # TRAIN AND EVALUATE EACH MODEL
    # ======================================================

    for model_name, classifier in models.items():

        print("\n" + "-" * 60)
        print(f"Training {model_name}...")
        print("-" * 60)

        # Create a TF-IDF and classifier pipeline
        pipeline = Pipeline([
            (
                "tfidf",
                TfidfVectorizer(
                    lowercase=True,
                    stop_words="english",
                    ngram_range=(1, 2)
                )
            ),
            ("classifier", classifier)
        ])

        # Train the model
        pipeline.fit(X_train, y_train)

        # Predict testing data
        y_pred = pipeline.predict(X_test)

        # ==================================================
        # CALCULATE EVALUATION METRICS
        # ==================================================

        accuracy = accuracy_score(y_test, y_pred)

        precision = precision_score(
            y_test,
            y_pred,
            average="macro",
            zero_division=0
        )

        recall = recall_score(
            y_test,
            y_pred,
            average="macro",
            zero_division=0
        )

        f1 = f1_score(
            y_test,
            y_pred,
            average="macro",
            zero_division=0
        )

        # Store the trained pipeline
        trained_models[model_name] = pipeline

        # Store evaluation results
        results.append({
            "Model": model_name,
            "Accuracy": round(accuracy, 4),
            "Precision": round(precision, 4),
            "Recall": round(recall, 4),
            "F1-Score": round(f1, 4)
        })

        # Display evaluation metrics
        print(f"\n{model_name} training completed!")

        print(f"Accuracy:  {accuracy:.4f}")
        print(f"Precision: {precision:.4f}")
        print(f"Recall:    {recall:.4f}")
        print(f"F1-Score:  {f1:.4f}")

        # Display classification report
        print("\nClassification Report:")

        print(
            classification_report(
                y_test,
                y_pred,
                labels=category_labels,
                zero_division=0
            )
        )

        # ==================================================
        # GENERATE AND SAVE CONFUSION MATRIX
        # ==================================================

        cm = confusion_matrix(
            y_test,
            y_pred,
            labels=category_labels
        )

        cm_df = pd.DataFrame(
            cm,
            index=category_labels,
            columns=category_labels
        )

        # Create a safe filename
        file_prefix = model_name.lower().replace(" ", "_")

        cm_path = (
            EVALUATION_DIR
            / f"{file_prefix}_confusion_matrix.csv"
        )

        cm_df.to_csv(cm_path)

        print("Confusion matrix saved:", cm_path)

        # ==================================================
        # SAVE TRAINED MODEL
        # ==================================================

        model_path = (
            MODEL_DIR
            / f"{file_prefix}.joblib"
        )

        joblib.dump(pipeline, model_path)

        print("Trained model saved:", model_path)

    # ======================================================
    # MODEL PERFORMANCE COMPARISON
    # ======================================================

    results_df = pd.DataFrame(results)

    print("\n" + "=" * 60)
    print("MODEL PERFORMANCE COMPARISON")
    print("=" * 60)

    print(results_df.to_string(index=False))

    # ======================================================
    # SAVE MODEL COMPARISON RESULTS
    # ======================================================

    results_path = (
        EVALUATION_DIR
        / "model_results.csv"
    )

    results_df.to_csv(results_path, index=False)

    print("\nModel comparison saved:", results_path)

    # ======================================================
    # DISPLAY BEST MODEL
    # ======================================================

    best_model = results_df.loc[
        results_df["F1-Score"].idxmax()
    ]

    print("\n" + "=" * 60)
    print("BEST PERFORMING MODEL")
    print("=" * 60)

    print("Model:", best_model["Model"])
    print("Accuracy:", best_model["Accuracy"])
    print("Macro F1-Score:", best_model["F1-Score"])

    print("\nAll four models trained and saved successfully!")


# ==========================================================
# PROGRAM ENTRY POINT
# ==========================================================

if __name__ == "__main__":
    train_models()

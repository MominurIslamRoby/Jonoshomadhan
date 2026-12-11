
import pandas as pd
from pathlib import Path
from sklearn.feature_extraction.text import TfidfVectorizer

# Locate ML module directory
CURRENT_FOLDER = Path(__file__).resolve().parents[1]

# Dataset paths
TRAIN_PATH = CURRENT_FOLDER / "dataset" / "train.csv"
TEST_PATH = CURRENT_FOLDER / "dataset" / "test.csv"


def extract_features():
    # Load training and testing datasets
    train_df = pd.read_csv(TRAIN_PATH)
    test_df = pd.read_csv(TEST_PATH)

    # Separate complaint descriptions
    X_train = train_df["description"]
    X_test = test_df["description"]

    # Initialize TF-IDF vectorizer
    vectorizer = TfidfVectorizer(
        lowercase=True,
        stop_words="english",
        ngram_range=(1, 2)
    )

    # Learn vocabulary and IDF from training data only
    X_train_tfidf = vectorizer.fit_transform(X_train)

    # Transform testing data using the same vocabulary
    X_test_tfidf = vectorizer.transform(X_test)

    # Display results
    print("=" * 50)
    print("TF-IDF FEATURE EXTRACTION")
    print("=" * 50)

    print("\nTraining feature matrix shape:")
    print(X_train_tfidf.shape)

    print("\nTesting feature matrix shape:")
    print(X_test_tfidf.shape)

    print("\nTotal vocabulary size:")
    print(len(vectorizer.vocabulary_))

    print("\nFirst 20 vocabulary terms:")
    print(list(vectorizer.get_feature_names_out()[:20]))

    print("\nTF-IDF extraction completed successfully!")


if __name__ == "__main__":
    extract_features()

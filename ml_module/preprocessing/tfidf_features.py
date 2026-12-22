
import pandas as pd
from pathlib import Path
from sklearn.feature_extraction.text import TfidfVectorizer

# Locate ML module directory
CURRENT_FOLDER = Path(__file__).resolve().parents[1]

# Dataset paths
TRAIN_PATH = CURRENT_FOLDER / "dataset" / "train.csv"
TEST_PATH = CURRENT_FOLDER / "dataset" / "test.csv"


def extract_features():
    
    train_df = pd.read_csv(TRAIN_PATH)
    test_df = pd.read_csv(TEST_PATH)

    X_train = train_df["description"]
    X_test = test_df["description"]

    vectorizer = TfidfVectorizer(
        lowercase=True,
        stop_words="english",
        ngram_range=(1, 2)
    )

    X_train_tfidf = vectorizer.fit_transform(X_train)

    X_test_tfidf = vectorizer.transform(X_test)
  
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

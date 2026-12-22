
import pandas as pd
from pathlib import Path
from sklearn.model_selection import train_test_split


CURRENT_FOLDER = Path(__file__).resolve().parents[1]


DATA_PATH = CURRENT_FOLDER / "dataset" / "synthetic_complaints.csv"
TRAIN_PATH = CURRENT_FOLDER / "dataset" / "train.csv"
TEST_PATH = CURRENT_FOLDER / "dataset" / "test.csv"


def split_dataset():
    
    df = pd.read_csv(DATA_PATH)

  
    X = df["description"]
    y = df["category"]

  
    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.20,
        random_state=42,
        stratify=y
    )

    
    train_df = pd.DataFrame({
        "description": X_train,
        "category": y_train
    })

   
    test_df = pd.DataFrame({
        "description": X_test,
        "category": y_test
    })

   
    train_df.to_csv(TRAIN_PATH, index=False)
    test_df.to_csv(TEST_PATH, index=False)

 
    print("=" * 50)
    print("DATASET SPLITTING RESULTS")
    print("=" * 50)

    print("\nTraining records:", len(train_df))
    print("Testing records:", len(test_df))

    print("\nTraining category distribution:")
    print(train_df["category"].value_counts())

    print("\nTesting category distribution:")
    print(test_df["category"].value_counts())

    print("\nDataset splitting completed successfully!")


if __name__ == "__main__":
    split_dataset()

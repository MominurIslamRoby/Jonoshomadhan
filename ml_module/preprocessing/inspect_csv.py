
import pandas as pd
from pathlib import Path

CURRENT_FOLDER = Path(__file__).resolve().parents[1]

DATA_PATH = (
    CURRENT_FOLDER
    / "dataset"
    / "synthetic_complaints.csv"
)


def inspect_csv(): 
    df = pd.read_csv(DATA_PATH)

    print("=" * 50)
    print("PANDAS DATASET INSPECTION")
    print("=" * 50) 
    print("\nFirst five records:")
    print(df.head())

    print("\nDataset shape:")
    print(df.shape)

    print("\nDataset information:")
    df.info()

    print("\nMissing values:")
    print(df.isnull().sum())

    print("\nDuplicate rows:")
    print(df.duplicated().sum())

    print("\nCategory distribution:")
    print(df["category"].value_counts())

    print("\nInspection completed!")


if __name__ == "__main__":
    inspect_csv()

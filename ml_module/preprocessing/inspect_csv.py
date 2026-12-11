
import pandas as pd
from pathlib import Path

# Locate the ML module directory
CURRENT_FOLDER = Path(__file__).resolve().parents[1]

# Dataset file path
DATA_PATH = (
    CURRENT_FOLDER
    / "dataset"
    / "synthetic_complaints.csv"
)


def inspect_csv():
    # Load CSV dataset
    df = pd.read_csv(DATA_PATH)

    print("=" * 50)
    print("PANDAS DATASET INSPECTION")
    print("=" * 50)

    # Display first five records
    print("\nFirst five records:")
    print(df.head())

    # Display dataset dimensions
    print("\nDataset shape:")
    print(df.shape)

    # Display column information
    print("\nDataset information:")
    df.info()

    # Check missing values
    print("\nMissing values:")
    print(df.isnull().sum())

    # Check duplicate rows
    print("\nDuplicate rows:")
    print(df.duplicated().sum())

    # Display category distribution
    print("\nCategory distribution:")
    print(df["category"].value_counts())

    print("\nInspection completed!")


if __name__ == "__main__":
    inspect_csv()

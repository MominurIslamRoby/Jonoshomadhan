import json
from pathlib import Path
from collections import Counter

# Step 1: Find the existing project folder
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Step 2: Locate the existing complaints JSON file
DATA_PATH = PROJECT_ROOT / "data" / "issues.json"


def load_complaints():
    """Read complaint records from the JSON file."""

    with open(DATA_PATH, "r", encoding="utf-8") as file:
        complaints = json.load(file)

    return complaints


def inspect_dataset(complaints):

    print("=" * 50)
    print("JONOSHOMADHAN DATASET INSPECTION")
    print("=" * 50)

    # Total number of records
    print("\nTotal complaints:", len(complaints))

    # Display available columns
    if complaints:
        print("\nAvailable fields:")
        for field in complaints[0].keys():
            print("-", field)

    # Count complaints by category
    categories = [
        item.get("category")
        for item in complaints
        if item.get("category")
    ]

    category_counts = Counter(categories)

    print("\nCategory Distribution:")
    for category, count in category_counts.items():
        print(f"{category}: {count}")

    # Check missing descriptions and categories
    missing_description = 0
    missing_category = 0

    for item in complaints:

        if not str(item.get("description") or "").strip():
            missing_description += 1

        if not str(item.get("category") or "").strip():
            missing_category += 1

    print("\nData Quality Check:")
    print("Missing descriptions:", missing_description)
    print("Missing categories:", missing_category)

    # Display sample complaint records
    print("\nSample Complaints:")

    for item in complaints[:3]:
        print("\nDescription:", item.get("description"))
        print("Category:", item.get("category"))

    print("\nInspection completed!")


if __name__ == "__main__":

    try:
        data = load_complaints()
        inspect_dataset(data)

    except FileNotFoundError:
        print("ERROR: issues.json file was not found.")

    except json.JSONDecodeError:
        print("ERROR: issues.json contains invalid JSON.")

    except Exception as error:
        print("Unexpected error:", error)

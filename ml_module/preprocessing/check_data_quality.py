
import json
from pathlib import Path
from collections import Counter


PROJECT_ROOT = Path(__file__).resolve().parents[2]


DATA_PATH = PROJECT_ROOT / "data" / "issues.json"


EXPECTED_CATEGORIES = {
    "Waste Management",
    "Road Maintenance",
    "Drainage",
    "Street Lighting",
    "Public Facilities"
}


def main():

    
    with open(DATA_PATH, "r", encoding="utf-8") as file:
        complaints = json.load(file)

    print("=" * 50)
    print("DATA QUALITY ANALYSIS")
    print("=" * 50)

    
    ids = [item.get("issue_id") for item in complaints]
    duplicate_ids = [
        item for item, count in Counter(ids).items()
        if item is not None and count > 1
    ]

    print("\nDuplicate IDs:", duplicate_ids)

    
    descriptions = [
        str(item.get("description") or "").strip().lower()
        for item in complaints
        if str(item.get("description") or "").strip()
    ]

    description_counts = Counter(descriptions)

    duplicate_descriptions = [
        description
        for description, count in description_counts.items()
        if count > 1
    ]

    print("Duplicate descriptions:", duplicate_descriptions)

    
    actual_categories = {
        item.get("category")
        for item in complaints
        if item.get("category")
    }

    unknown_categories = actual_categories - EXPECTED_CATEGORIES

    print("Unknown categories:", unknown_categories)

    
    category_counts = Counter(
        item.get("category")
        for item in complaints
        if item.get("category")
    )

    print("\nCategory Balance:")

    for category in sorted(EXPECTED_CATEGORIES):
        count = category_counts.get(category, 0)
        print(f"{category}: {count}")

    print("\nQuality analysis completed!")


if __name__ == "__main__":
    main()


import csv
from pathlib import Path

# Find the project folder
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Output CSV file
OUTPUT_PATH = Path(__file__).resolve().parent / "synthetic_complaints.csv"


# Synthetic complaint examples grouped by category
synthetic_data = {

    "Waste Management": [
        "Garbage has not been collected from the local market.",
        "Waste bins are overflowing near the residential area.",
        "Uncollected household waste is creating a bad smell.",
        "The garbage collection truck did not visit our street.",
        "Rubbish has been dumped beside the public road.",
        "The community waste container is completely full.",
        "Garbage is scattered around the neighborhood.",
        "Waste has remained uncollected for several days.",
        "The public dustbin needs regular cleaning.",
        "Household garbage is blocking the roadside.",
        "There is a large pile of waste near the school gate.",
        "The market area needs urgent garbage collection.",
        "Waste bins have not been emptied this week.",
        "People are dumping rubbish beside the playground.",
        "The garbage collection service is irregular.",
        "A broken waste container is spreading rubbish.",
        "The roadside garbage pile is attracting insects.",
        "The neighborhood needs additional waste bins.",
        "Collected garbage has been left beside the road.",
        "Waste disposal is becoming a problem in our area."
    ],

    "Road Maintenance": [
        "Several potholes are damaging vehicles on this road.",
        "The road surface is badly damaged.",
        "A large pothole has appeared near the school.",
        "The road needs urgent repair.",
        "The footpath is broken and difficult to use.",
        "Cracks have developed across the main road.",
        "The road surface has become uneven.",
        "A section of the road has collapsed.",
        "The damaged road is creating traffic problems.",
        "The pavement needs maintenance.",
        "The road has many dangerous potholes.",
        "The roadside footpath is damaged.",
        "Vehicles are struggling to pass through the broken road.",
        "The road near the market needs resurfacing.",
        "A damaged section of the street needs repair.",
        "The road is too narrow for regular traffic.",
        "Loose stones are scattered across the road.",
        "The pedestrian walkway needs reconstruction.",
        "The road surface becomes dangerous during rain.",
        "A broken manhole cover is creating a road hazard."
    ],

    "Drainage": [
        "The drain is blocked and water is accumulating.",
        "Waterlogging occurs after heavy rainfall.",
        "The drainage system is not working properly.",
        "Dirty water is overflowing from the roadside drain.",
        "The drain needs immediate cleaning.",
        "Rainwater cannot flow through the blocked drainage channel.",
        "The street remains flooded after rainfall.",
        "A damaged drain is leaking wastewater.",
        "The drainage pipe is clogged with rubbish.",
        "Standing water is creating problems for residents.",
        "The roadside drain is completely blocked.",
        "Water is overflowing onto the footpath.",
        "The drainage channel needs repair.",
        "Wastewater is accumulating near the residential buildings.",
        "The drain cover is broken and unsafe.",
        "Rainwater is unable to leave the street.",
        "The drainage line is causing waterlogging.",
        "A blocked sewer is creating an unpleasant smell.",
        "The drain is overflowing near the local market.",
        "Floodwater remains on the road because of poor drainage."
    ],

    "Street Lighting": [
        "Streetlights are not working at night.",
        "A streetlight pole is damaged.",
        "The road becomes dark because the lights are broken.",
        "Several streetlights have stopped working.",
        "The streetlight near the school is not functioning.",
        "A broken lamp needs replacement.",
        "The street lighting system needs maintenance.",
        "The streetlight switches off every evening.",
        "There is no working streetlight near the market.",
        "The road needs additional street lighting.",
        "A streetlight is flickering continuously.",
        "The lamp post is damaged and leaning.",
        "The street remains dark after sunset.",
        "The streetlight bulb needs replacement.",
        "Several lamps along the road are inactive.",
        "The public road has insufficient lighting.",
        "A damaged electrical connection affects the streetlight.",
        "The streetlight near the bus stop is broken.",
        "The lamp post needs urgent repair.",
        "The pedestrian area is poorly illuminated at night."
    ],

    "Public Facilities": [
        "Broken benches in the park need repair.",
        "The playground equipment requires maintenance.",
        "The public toilet is not properly maintained.",
        "The community park needs renovation.",
        "The public seating area is damaged.",
        "The children's playground equipment is broken.",
        "The park boundary fence needs repair.",
        "The public water fountain is not working.",
        "The community center requires maintenance.",
        "The public facility is damaged and unsafe.",
        "The park entrance gate is broken.",
        "The public restroom needs cleaning and repair.",
        "The playground slide is damaged.",
        "The benches near the community center are broken.",
        "The public recreation area needs maintenance.",
        "The park has damaged walking paths.",
        "The community hall requires urgent repair.",
        "The public seating arrangement is unsafe.",
        "The children's play area needs renovation.",
        "The public facility is not accessible to residents."
    ]
}


def create_dataset():

    records = []

    # Convert examples into individual records
    for category, descriptions in synthetic_data.items():

        for description in descriptions:

            records.append({
                "description": description,
                "category": category,
                "data_source": "synthetic"
            })

    # Save records to CSV
    with open(OUTPUT_PATH, "w", newline="", encoding="utf-8") as file:

        fieldnames = [
            "description",
            "category",
            "data_source"
        ]

        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames
        )

        writer.writeheader()
        writer.writerows(records)

    print("Synthetic dataset created successfully!")
    print("Total records:", len(records))
    print("Saved location:", OUTPUT_PATH)


if __name__ == "__main__":
    create_dataset()

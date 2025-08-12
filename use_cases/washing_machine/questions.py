"""Smart home assistant specific questions for the smart assistant use case."""

import argparse

questions = [
    "Start a quick wash please.",
    "Wash my sports clothes and have them ready to dry before 5 PM.",
    "Do a cotton cycle and use the PV power as much as possible.",
    "Run a hot wash for bed sheets when water is cheapest.",
    "Do a 40°C wash for my white clothes.",
    "Make sure the laundry finishes by tomorrow morning.",
    "Do an eco wash and finish before the evening.",
    "Have the clothes ready to dry around noon tomorrow.",
]

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Retrieve a specific smart home assistant question by its index.")
    parser.add_argument(
        "-i", "--index", type=int, required=True,
        help=f"The index of the question to retrieve (between 0 and {len(questions) - 1})."
    )
    args = parser.parse_args()

    if 0 <= args.index < len(questions):
        print(questions[args.index])
    else:
        print(f"Error: Index out of range. Please provide an index between 0 and {len(questions) - 1}.")

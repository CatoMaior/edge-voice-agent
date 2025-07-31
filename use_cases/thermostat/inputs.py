"""Sample input phrases for the smart thermostat use case."""

import argparse

inputs = [
    "I feel cold in the house, can you warm a bit the room?",
    "I'm out in a couple hours and I'll be back tomorrow morning. I want the home to be warm when I'm back, but I don't need to heat the house when I'm away",
    "All good, I'm leaving. See you tomorrow"
]

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Retrieve a specific thermostat input by its index.")
    parser.add_argument(
        "-i", "--index", type=int, required=True,
        help=f"The index of the input to retrieve (between 0 and {len(inputs) - 1})."
    )
    args = parser.parse_args()

    if 0 <= args.index < len(inputs):
        print(inputs[args.index])
    else:
        print(f"Error: Index out of range. Please provide an index between 0 and {len(inputs) - 1}.")
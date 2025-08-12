"""Sample input phrases for the smart home assistant use case."""

import argparse

inputs = [
    "I loaded the washing machine for a delicate cycle. Start it at the best time",
    "I need this clothes to be ready and dry by 3 PM",
    "All good, proceed, I'll get the clothes when they are ready",
]

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Retrieve a specific smart assistant input by its index.")
    parser.add_argument(
        "-i", "--index", type=int, required=True,
        help=f"The index of the input to retrieve (between 0 and {len(inputs) - 1})."
    )
    args = parser.parse_args()

    if 0 <= args.index < len(inputs):
        print(inputs[args.index])
    else:
        print(f"Error: Index out of range. Please provide an index between 0 and {len(inputs) - 1}.")

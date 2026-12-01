import argparse
import importlib
from pathlib import Path


def load_input_data(puzzle_code: str) -> list[int]:
    result = []

    input_path = Path(f"./puzzle_inputs/puzzle_{puzzle_code}.txt").absolute()

    with open(input_path, "r") as input_file:
        input_data = input_file.read()

    for line in input_data.splitlines():
        line = line.strip()
        if not line:
            continue
        result.append(int(line))

    return result


def puzzle_number_to_code(puzzle_number: int) -> str:
    return f"{puzzle_number:02d}"


def run_puzzle(puzzle_number: int) -> object:
    puzzle_code = puzzle_number_to_code(puzzle_number)

    puzzle_data = load_input_data(puzzle_code=puzzle_code)

    puzzle = importlib.import_module(f"advent.puzzle_{puzzle_code}")
    return puzzle.main(puzzle_data)


def main():
    parser = argparse.ArgumentParser(
        description="Run the given-numbered puzzle script and pass it the matching given-numbered input"
    )
    parser.add_argument("puzzle_number", type=int, help="Number of the puzzle to run")

    args = parser.parse_args()

    run_puzzle(args.puzzle_number)


if __name__ == "__main__":
    main()

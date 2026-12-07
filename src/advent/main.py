import argparse
import importlib
import logging
from pathlib import Path

from advent import LOGGER_NAME

logger = logging.getLogger(LOGGER_NAME)


def get_puzzle_data_directory() -> Path:
    return (Path(__file__).parent.parent.parent / "puzzle_inputs").absolute()


def load_input_data(puzzle_code: str) -> str:
    input_path = get_puzzle_data_directory() / f"puzzle_{puzzle_code}.txt"

    with open(input_path, "r") as input_file:
        input_data = input_file.read()

    return input_data


def puzzle_number_to_code(puzzle_number: int) -> str:
    return f"{puzzle_number:02d}"


def parse_puzzle_code(puzzle_code: str) -> tuple[str, int]:
    main_number, sub_number = puzzle_code.split(".")

    main_code = puzzle_number_to_code(int(main_number))
    return main_code, int(sub_number)


def run_puzzle(puzzle_code: str, data_override: str | None = None) -> object:
    main_code, sub_code = parse_puzzle_code(puzzle_code)

    if data_override:
        puzzle_data = data_override
    else:
        puzzle_data = load_input_data(puzzle_code=main_code)

    puzzle = importlib.import_module(f"advent.puzzle_{main_code}")

    return puzzle.main(puzzle_data, sub_code)


def main():
    parser = argparse.ArgumentParser(
        description="Run the given-numbered puzzle script and pass it the matching given-numbered input"
    )
    parser.add_argument(
        "puzzle_code",
        type=str,
        help="Code of the puzzle to run, specified as <day>.<sub-puzzle>, eg '1.2'",
    )
    parser.add_argument(
        "--override-path",
        type=str,
        help="Optional file path to load test data from instead of the official input",
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Enable debug logging",
    )

    args = parser.parse_args()

    if args.verbose:
        logger.setLevel(logging.DEBUG)

    # TODO learn some better just-fu to have this be properly optional, oh welllll
    if args.override_path and args.override_path != "NONE":
        with open(Path(args.override_path).absolute(), "r") as input_file:
            override_data = input_file.read()
    else:
        override_data = None

    answer = run_puzzle(args.puzzle_code, data_override=override_data)
    logger.info(f"Answer: {answer}")


if __name__ == "__main__":
    main()

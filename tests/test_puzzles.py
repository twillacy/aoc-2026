import json
from pathlib import Path
from typing import Any

import pytest


from advent import main
from tests.constants import ALL_PUZZLE_CODES


@pytest.fixture
def test_data():
    return (Path(__file__).parent / "test_data").absolute()


@pytest.fixture
def answers(test_data):
    answers_path = test_data / "answers.json"
    with open(answers_path, "r") as answers_file:
        answers = json.load(answers_file)
    return answers


@pytest.fixture
def examples(test_data):
    answers_path = test_data / "examples.json"
    with open(answers_path, "r") as answers_file:
        answers = json.load(answers_file)
    return answers


@pytest.mark.parametrize("code", ALL_PUZZLE_CODES)
def test_puzzles(code, answers):
    expected_answer = answers[code]
    if expected_answer == "":
        pytest.skip("Answer not known yet, can't test!")

    print(f"Running puzzle {code}, expecting answer: {expected_answer}")
    assert main.run_puzzle(code) == expected_answer


@pytest.mark.parametrize("code", ALL_PUZZLE_CODES)
def test_examples(code, examples, test_data):
    puzzle_examples: list[dict[str, Any]] = examples[code]
    for example in puzzle_examples:
        input_data = example["input"]

        if input_data.endswith(".txt"):
            # treat as a path to additional data
            input_path = test_data / input_data
            with open(input_path, "r") as input_file:
                input_data = input_file.read()

        if "\n" in input_data:
            summary = "..."
        else:
            summary = input_data

        expected_answer = example["answer"]
        print(
            f"Running puzzle {code} with example input {summary}, expecting result: {expected_answer}"
        )
        assert main.run_puzzle(code, data_override=input_data) == expected_answer
        print("Success!")

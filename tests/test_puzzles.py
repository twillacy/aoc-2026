import json
import logging
from pathlib import Path
from typing import Any

import pytest


from advent import main, LOGGER_NAME
from tests.constants import ALL_PUZZLE_CODES

logger = logging.getLogger(LOGGER_NAME)
# always debug level in tests
DEFAULT_LOGLEVEL = logging.DEBUG
logger.setLevel(DEFAULT_LOGLEVEL)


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
    try:
        answer_and_options = answers[code]
    except KeyError:
        pytest.skip("Answer for this puzzle not yet known, can't test")
    expected_answer = answer_and_options["answer"]
    if expected_answer == "":
        pytest.skip("Answer not known yet, can't test!")

    if answer_and_options.get("suppress"):
        # ie. no debug output because this puzzle runner is too noisy
        logger.setLevel(logging.INFO)
    else:
        # set it back afterwards, otherwise other runners are stuck at the wrong level
        # TODO should i be doing something better than this?
        logger.setLevel(DEFAULT_LOGLEVEL)

    logger.info(f"Running puzzle {code}, expecting answer: {expected_answer}")
    assert main.run_puzzle(code) == expected_answer


@pytest.mark.parametrize("code", ALL_PUZZLE_CODES)
def test_examples(code, examples, test_data):
    puzzle_examples: list[dict[str, Any]] = examples[code]
    for example in puzzle_examples:
        input_data = example["input"]
        summary = input_data

        if input_data.endswith(".txt"):
            summary = f"(from file: {input_data})"
            # treat as a path to additional data
            input_path = test_data / input_data
            with open(input_path, "r") as input_file:
                input_data = input_file.read()

        expected_answer = example["answer"]
        logger.info(
            f"Running puzzle {code} with example input {summary}, expecting result: {expected_answer}"
        )
        answer = main.run_puzzle(code, data_override=input_data)
        logger.info("Answer: %s", answer)
        assert answer == expected_answer
        logger.info("Success!")

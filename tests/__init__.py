import json
from pathlib import Path
from typing import Any


def get_test_data_path():
    return (Path(__file__).parent / "test_data").absolute()


def get_answers() -> dict[str, Any]:
    answers_path = get_test_data_path() / "answers.json"
    with open(answers_path, "r") as answers_file:
        answers = json.load(answers_file)
    return answers


def get_examples() -> dict[str, Any]:
    answers_path = get_test_data_path() / "examples.json"
    with open(answers_path, "r") as answers_file:
        answers = json.load(answers_file)
    return answers


ANSWERS = get_answers()
EXAMPLES = get_examples()

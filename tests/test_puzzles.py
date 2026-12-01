import json
from pathlib import Path

import pytest


from advent import main


@pytest.fixture
def answers():
    answers_path = (Path(__file__).parent / "test_data" / "answers.json").absolute()
    with open(answers_path, "r") as answers_file:
        answers = json.load(answers_file)
    return answers


@pytest.mark.parametrize("number", [1, 2])
def test_puzzles(number, answers):
    assert main.run_puzzle(number) == answers[str(number)]

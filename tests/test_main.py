import subprocess

import pytest

from advent import main


@pytest.mark.parametrize(
    "number,expected_result",
    [
        (1, "01"),
        (13, "13"),
        (42, "42"),
    ],
)
def test_puzzle_number_to_code(number, expected_result):
    assert main.puzzle_number_to_code(number) == expected_result


def test_load_input_data():
    input_data = main.load_input_data("01")

    assert type(input_data) is list
    assert len(input_data) == 1999

    for entry in input_data:
        assert type(entry) is int


@pytest.mark.parametrize("number", [1, 2])
def test_commandline(number):
    subprocess.check_call(f"just run {number}")


def test_commandline_fails():
    # errors on unsupported number
    with pytest.raises(subprocess.CalledProcessError):
        subprocess.check_call("just run 999")

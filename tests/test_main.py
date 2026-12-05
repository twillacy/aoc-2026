import subprocess

import pytest

from advent import main
# from tests import ANSWERS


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

    assert input_data
    assert type(input_data) is str


# @pytest.mark.parametrize("number", ANSWERS.keys())
# def test_commandline(number):
#     pytest.skip("A bit slow/unnecessary really")
#     subprocess.check_call(f"just run {number}")


def test_commandline_fails():
    # errors on unsupported number
    with pytest.raises(subprocess.CalledProcessError):
        subprocess.check_call("just run 999")

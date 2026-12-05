import pytest

from advent.puzzle_05 import (
    Append,
    Multiply,
    Divide,
    Replace,
    Octal,
    Backspace,
    parse_button,
)


@pytest.mark.parametrize(
    "string,button",
    [
        ("[9]", Append(9)),
        ("[*9]", Multiply(9)),
        ("[/2]", Divide(2)),
        ("[1->9]", Replace(1, 9)),
        ("[oct]", Octal()),
        ("[bksp]", Backspace()),
    ],
)
def test_button_parsing(string, button):
    assert parse_button(string) == button


@pytest.mark.parametrize(
    "input,button,output",
    [
        (0, Append(9), 9),
        (1, Append(9), 19),
        (123, Append(9), 1239),
        (0, Multiply(11), 0),
        (123, Multiply(11), 1353),
        (0, Divide(7), 0),
        (118, Divide(7), 16),
        (16, Divide(7), 2),
        (101, Replace(1, 8), 808),
        (0, Replace(0, 8), 8),
        (123, Octal(), 173),
        (173, Octal(), 255),
        (26, Backspace(), 2),
        (2, Backspace(), 0),
    ],
)
def test_apply_buttons(input, button, output):
    assert button.apply(input) == output

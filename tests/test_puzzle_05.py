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

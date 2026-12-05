import logging
import re
from typing import Self

from advent import LOGGER_NAME

logger = logging.getLogger(LOGGER_NAME)

MAX_DIGITS = 4


class Button:
    button_regex: str = ""

    @classmethod
    def matches(cls, value: str) -> re.Match[str] | None:
        if not cls.button_regex:
            raise NotImplementedError
        return re.match(cls.button_regex, value)

    @classmethod
    def from_match(cls, match: re.Match[str]) -> Self:
        return cls()

    def __init__(self) -> None:
        pass

    def can_start(self) -> bool:
        raise NotImplementedError

    def apply(self, value: int) -> int:
        raise NotImplementedError


class Append(Button):
    # [A]
    button_regex = r"\[(\d)\]"

    def __eq__(self, value: object) -> bool:
        if type(value) is type(self):
            return self.number == value.number
        return False

    def __str__(self) -> str:
        return f"Append(value={self.number})"

    @classmethod
    def from_match(cls, match: re.Match[str]) -> Self:
        return cls(int(match.group(1)))

    def __init__(self, number: int):
        self.number = number

    def can_start(self) -> bool:
        return self.number > 0

    def apply(self, value: int) -> int:
        new_value = int(str(value) + str(self.number))
        if len(str(new_value)) > MAX_DIGITS:
            return value
        return new_value


class Multiply(Button):
    # [*A]
    button_regex = r"\[\*(\d)\]"

    def __eq__(self, value: object) -> bool:
        if type(value) is type(self):
            return self.number == value.number
        return False

    def __str__(self) -> str:
        return f"Multiply(value={self.number})"

    @classmethod
    def from_match(cls, match: re.Match[str]) -> Self:
        return cls(int(match.group(1)))

    def __init__(self, number: int):
        self.number = number

    def can_start(self) -> bool:
        return False

    def apply(self, value: int) -> int:
        new_value = value * self.number
        if len(str(new_value)) > MAX_DIGITS:
            return value
        return new_value


class Divide(Button):
    # [/A]
    button_regex = r"\[\/(\d)\]"

    def __eq__(self, value: object) -> bool:
        if type(value) is type(self):
            return self.number == value.number
        return False

    def __str__(self) -> str:
        return f"Divide(value={self.number})"

    @classmethod
    def from_match(cls, match: re.Match[str]) -> Self:
        return cls(int(match.group(1)))

    def __init__(self, number: int):
        self.number = number

    def can_start(self) -> bool:
        return False

    def apply(self, value: int) -> int:
        new_value = value // self.number
        if len(str(new_value)) > MAX_DIGITS:
            return value
        return new_value


class Replace(Button):
    # [A->B]
    button_regex = r"\[(\d)->(\d)\]"

    def __eq__(self, value: object) -> bool:
        if type(value) is type(self):
            return (
                self.from_number == value.from_number
                and self.to_number == value.to_number
            )
        return False

    def __str__(self) -> str:
        return f"Replace(from={self.from_number}, to={self.to_number})"

    @classmethod
    def from_match(cls, match: re.Match[str]) -> Self:
        return cls(int(match.group(1)), int(match.group(2)))

    def __init__(self, from_number: int, to_number: int):
        self.from_number = from_number
        self.to_number = to_number

    def can_start(self) -> bool:
        # can only start if we can replace the 0 to anything else
        return self.from_number == 0 and self.to_number > 0

    def apply(self, value: int) -> int:
        new_value = int(str(value).replace(str(self.from_number), str(self.to_number)))
        if len(str(new_value)) > MAX_DIGITS:
            return value
        return new_value


class Octal(Button):
    # [oct]
    button_regex = r"\[oct\]"

    def __eq__(self, value: object) -> bool:
        return type(value) is type(self)

    def __str__(self) -> str:
        return "Octal()"

    def can_start(self) -> bool:
        return False

    def apply(self, value: int) -> int:
        new_value = int(str(oct(value))[2:])
        if len(str(new_value)) > MAX_DIGITS:
            return value
        return new_value


class Backspace(Button):
    # [bksp]
    button_regex = r"\[bksp\]"

    def __eq__(self, value: object) -> bool:
        return type(value) is type(self)

    def __str__(self) -> str:
        return "Backspace()"

    def can_start(self) -> bool:
        return False

    def apply(self, value: int) -> int:
        result = str(value)[:-1]
        if not result:
            result = 0
        return int(result)


BUTTONS = (Append, Multiply, Divide, Replace, Octal, Backspace)


def parse_button(string: str) -> Button | None:
    for button_type in BUTTONS:
        if match := button_type.matches(string):
            return button_type.from_match(match)
    return None


def walk_buttons(
    available_buttons: list[Button],
    results: dict[int, list[Button]],
    visited: set[int],
    depth: int,
    max_depth: int | None,
):
    if max_depth is not None:
        if depth > max_depth:
            return

    to_add: list[tuple[int, Button]] = []

    for value, _buttons in results.items():
        if value in visited:
            continue
        for button in available_buttons:
            result = button.apply(value)
            if result not in results:
                to_add.append((result, button))
        visited.add(value)

    for result, button in to_add:
        results.setdefault(result, []).append(button)

    if len(visited) == len(results):
        return

    walk_buttons(available_buttons, results, visited, depth + 1, max_depth)


def main(input_data: str, sub_puzzle: int) -> int:
    tokens = input_data.split(" ")

    buttons: list[Button] = []
    starters: list[Button] = []

    results: dict[int, list[Button]] = {}

    if sub_puzzle == 2:
        max_depth = None
    else:
        max_depth = 3

    while tokens:
        token = tokens.pop()
        if button := parse_button(token):
            buttons.append(button)
            if button.can_start():
                starters.append(button)

    START = 0
    results[START] = []
    visited: set[int] = {
        0,
    }

    for button in starters:
        result = button.apply(START)
        if result not in results:
            results.setdefault(result, []).append(button)

    # depth 1 pre-cooked above
    walk_buttons(buttons, results, visited, 2, max_depth)

    grand_total = 0
    for value in sorted(results):
        _buttons = results[value]
        logger.debug("%i: (%s)", value, ", ".join([str(button) for button in _buttons]))
        grand_total += value

    return grand_total

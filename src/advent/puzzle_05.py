import re
from typing import Self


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


class Octal(Button):
    # [oct]
    button_regex = r"\[oct\]"

    def __eq__(self, value: object) -> bool:
        return type(value) is type(self)

    def __str__(self) -> str:
        return "Octal()"

    def can_start(self) -> bool:
        return False


class Backspace(Button):
    # [bksp]
    button_regex = r"\[bksp\]"

    def __eq__(self, value: object) -> bool:
        return type(value) is type(self)

    def __str__(self) -> str:
        return "Backspace()"

    def can_start(self) -> bool:
        return False


BUTTONS = (Append, Multiply, Divide, Replace, Octal, Backspace)


def parse_button(string: str) -> Button | None:
    for button_type in BUTTONS:
        if match := button_type.matches(string):
            return button_type.from_match(match)
    return None


def main(input_data: str, sub_puzzle: int) -> int:
    tokens = input_data.split(" ")

    buttons: list[Button] = []
    starters: list[Button] = []

    while tokens:
        token = tokens.pop()
        if button := parse_button(token):
            buttons.append(button)
            if button.can_start():
                starters.append(button)

    print("All buttons: " + ", ".join([str(button) for button in buttons]))
    print("Valid starting points: " + ", ".join([str(button) for button in starters]))

import re


class Button:
    button_regex: str = ""

    @classmethod
    def matches(cls, value: str) -> bool:
        if not cls.button_regex:
            raise NotImplementedError
        return bool(re.match(cls.button_regex, value))

    def __str__(self) -> str:
        return f'{type(self).__name__}(value="{self.button_text}")'

    def __init__(self, text) -> None:
        self.button_text = text

    def can_start(self) -> bool:
        raise NotImplementedError

    def apply(self, value: int) -> int:
        raise NotImplementedError


class Append(Button):
    # [A]
    button_regex = r"\[(\d)\]"


class Multiply(Button):
    # [*A]
    button_regex = r"\[\*(\d)\]"


class Divide(Button):
    # [/A]
    button_regex = r"\[\/(\d)\]"


class Replace(Button):
    # [A->B]
    button_regex = r"\[(\d)->(\d)\]"


class Octal(Button):
    # [oct]
    button_regex = r"\[oct\]"


class Backspace(Button):
    # [bksp]
    button_regex = r"\[bksp\]"


BUTTONS = (Append, Multiply, Divide, Replace, Octal, Backspace)


def main(input_data: str, sub_puzzle: int) -> int:
    tokens = input_data.split(" ")

    buttons: list[Button] = []

    while tokens:
        token = tokens.pop()

        for button_type in BUTTONS:
            if button_type.matches(token):
                buttons.append(button_type(token))
                break

    print([str(button) for button in buttons])

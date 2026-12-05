import re


class Button:
    button_regex: str = ""

    @classmethod
    def matches(cls, value: str) -> bool:
        if not cls.button_regex:
            raise NotImplementedError
        return bool(re.match(cls.button_regex, value))

    def __init__(self, text) -> None:
        self.button_text = text
        self.match = re.match(self.button_regex, self.button_text)

    def can_start(self) -> bool:
        raise NotImplementedError

    def apply(self, value: int) -> int:
        raise NotImplementedError


class Append(Button):
    # [A]
    button_regex = r"\[(\d)\]"

    def __str__(self) -> str:
        return f"Append(value={self.number})"

    def __init__(self, text: str):
        super(Append, self).__init__(text)
        assert self.match
        self.number = int(self.match.group(1))

    def can_start(self) -> bool:
        return self.number > 0


class Multiply(Button):
    # [*A]
    button_regex = r"\[\*(\d)\]"

    def __str__(self) -> str:
        return f"Multiply(value={self.number})"

    def __init__(self, text: str):
        super(Multiply, self).__init__(text)
        assert self.match
        self.number = int(self.match.group(1))


class Divide(Button):
    # [/A]
    button_regex = r"\[\/(\d)\]"

    def __str__(self) -> str:
        return f"Divide(value={self.number})"

    def __init__(self, text: str):
        super(Divide, self).__init__(text)
        assert self.match
        self.number = int(self.match.group(1))


class Replace(Button):
    # [A->B]
    button_regex = r"\[(\d)->(\d)\]"

    def __str__(self) -> str:
        return f"Replace(from={self.from_number}, to={self.to_number})"

    def __init__(self, text: str):
        super(Replace, self).__init__(text)
        assert self.match
        self.from_number = int(self.match.group(1))
        self.to_number = int(self.match.group(2))


class Octal(Button):
    # [oct]
    button_regex = r"\[oct\]"

    def __str__(self) -> str:
        return "Octal()"


class Backspace(Button):
    # [bksp]
    button_regex = r"\[bksp\]"

    def __str__(self) -> str:
        return "Backspace()"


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

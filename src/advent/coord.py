from typing import Self


class Coordinate:
    def __init__(self, x: int, y: int) -> None:
        self.x = x
        self.y = y

    def __str__(self) -> str:
        return f"({self.x},{self.y})"

    def __eq__(self, value: object) -> bool:
        if type(value) is not type(self):
            return False
        return self.x == value.x and self.y == value.y

    def __add__(self, other) -> Self:
        if type(other) is not Coordinate:
            raise TypeError("__add__ only defined for Coordinate + Coordinate!")
        return type(self)(x=self.x + other.x, y=self.y + other.y)

    def between(self, other: Self) -> Self:
        # TODO just stubbed, implement against tests later
        return self

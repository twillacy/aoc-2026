from typing import Self


class Coordinate:
    def __init__(self, x: int, y: int) -> None:
        self.x = x
        self.y = y

    def __hash__(self) -> int:
        return hash((self.x, self.y))

    def __str__(self) -> str:
        return f"{self.x},{self.y}"

    def __eq__(self, value: object) -> bool:
        if type(value) is not type(self):
            return False
        return self.x == value.x and self.y == value.y

    def __add__(self, other) -> Self:
        if type(other) is not Coordinate:
            raise TypeError("__add__ only defined for Coordinate + Coordinate!")
        return type(self)(x=self.x + other.x, y=self.y + other.y)

    def __sub__(self, other):
        if type(other) is not Coordinate:
            raise TypeError("__sub__ only defined for Coordinate - Coordinate!")
        return type(self)(x=self.x - other.x, y=self.y - other.y)

    def __mul__(self, other):
        if type(other) in (float, int):
            return type(self)(x=round(self.x * other), y=round(self.y * other))
        elif type(other) is type(self):
            return type(self)(x=round(self.x * other.x), y=round(self.y * other.y))
        else:
            raise TypeError("__mul__ only defined for float, int, Coordinate!")

    def between(self, other: Self) -> Self:
        direction: Coordinate = other - self
        return self + direction * 0.5

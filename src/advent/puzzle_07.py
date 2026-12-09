import logging
import re
from typing import Self

from advent import LOGGER_NAME
from advent.coord import Coordinate


logger = logging.getLogger(LOGGER_NAME)

LocationID = str


class LocationRule:
    regex: str = ""

    @classmethod
    def matches(cls, value: str) -> re.Match[str] | None:
        if not cls.regex:
            raise NotImplementedError
        return re.match(cls.regex, value)

    @classmethod
    def from_match(cls, match: re.Match[str]) -> Self:
        return cls(id=match.group(1))

    def __init__(self, id: LocationID) -> None:
        self.id = id


class Exact(LocationRule):
    # A is at 10606,13707
    regex = r"([A-Z]+) is at (\-?\d+),(\-?\d+)"

    @classmethod
    def from_match(cls, match: re.Match[str]) -> Self:
        return cls(
            id=match.group(1),
            location=Coordinate(int(match.group(2)), int(match.group(3))),
        )

    def __str__(self):
        return f"{self.id} is exactly: {self.location}"

    def __init__(self, id: str, location: Coordinate) -> None:
        super(Exact, self).__init__(id=id)
        self.location = location


class Offset(LocationRule):
    # B is +17,-161 from A
    # NOTE: don't care about "+" when it's present, do care about "-"
    regex = r"([A-Z]+) is \+?(\-?\d+),\+?(\-?\d+) from ([A-Z]+)"

    @classmethod
    def from_match(cls, match: re.Match[str]) -> Self:
        return cls(
            id=match.group(1),
            offset=Coordinate(int(match.group(2)), int(match.group(3))),
            offset_from=match.group(4),
        )

    def __str__(self):
        return f"{self.id} is offset: {self.offset} from: {self.offset_from}"

    def __init__(self, id: str, offset: Coordinate, offset_from: LocationID) -> None:
        super(Offset, self).__init__(id=id)
        self.offset = offset
        self.offset_from = offset_from


class Between(LocationRule):
    # D is between E and B
    regex = r"([A-Z]+) is between ([A-Z]+) and ([A-Z]+)"

    @classmethod
    def from_match(cls, match: re.Match[str]) -> Self:
        return cls(
            id=match.group(1),
            a=match.group(2),
            b=match.group(3),
        )

    def __str__(self):
        return f"{self.id} is between: {self.a} and {self.b}"

    def __init__(self, id: str, a: LocationID, b: LocationID) -> None:
        super(Between, self).__init__(id=id)
        self.a = a
        self.b = b


RULES = (Exact, Offset, Between)


def main(input_data: str, sub_puzzle: int) -> str:
    rules_by_id: dict[LocationID, LocationRule] = {}

    for line in input_data.splitlines():
        line = line.strip()
        if not line:
            continue

        for rule_type in RULES:
            if match := rule_type.matches(line):
                rule = rule_type.from_match(match)
                rules_by_id[rule.id] = rule

    for rule in rules_by_id.values():
        logger.debug("Rule: %s", rule)

    return "dunno"

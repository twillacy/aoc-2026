import logging
import re
from collections import defaultdict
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

    def solve(self, available_rules: dict[LocationID, Self]) -> Coordinate:
        raise NotImplementedError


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

    def solve(self, available_rules: dict[LocationID, LocationRule]) -> Coordinate:
        return self.location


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

    def solve(self, available_rules: dict[LocationID, LocationRule]) -> Coordinate:
        resolved_origin = available_rules[self.offset_from].solve(available_rules)
        return resolved_origin + self.offset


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

    def solve(self, available_rules: dict[LocationID, LocationRule]) -> Coordinate:
        resolved_a = available_rules[self.a].solve(available_rules)
        resolved_b = available_rules[self.b].solve(available_rules)
        return resolved_a.between(resolved_b)


RULES = (Exact, Offset, Between)


def main(input_data: str, sub_puzzle: int) -> str:
    rules_by_id: dict[LocationID, LocationRule] = {}

    if sub_puzzle == 1:
        target = "SHOVEL"
    elif sub_puzzle == 2:
        target = "X"
    else:
        raise ValueError("Unrecognized sub-puzzle")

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

    start = rules_by_id[target]

    if sub_puzzle == 2:
        # undefined location names -> rules that mention them
        rules_implying_locations: dict[LocationID, list[LocationRule]] = defaultdict(
            list
        )
        for rule in rules_by_id.values():
            if type(rule) is Exact:
                # can't imply anything
                continue
            if type(rule) is Offset:
                if rule.offset_from not in rules_by_id:
                    rules_implying_locations[rule.offset_from].append(rule)
            if type(rule) is Between:
                if rule.a not in rules_by_id:
                    rules_implying_locations[rule.a].append(rule)
                if rule.b not in rules_by_id:
                    rules_implying_locations[rule.b].append(rule)

        for location, implying_rules in rules_implying_locations.items():
            logger.debug(
                "Location '%s' is implied by rules: %s",
                location,
                [str(rule) for rule in implying_rules],
            )
        logger.debug(
            "^ Found %i locations implied somewhere but not explicitly defined",
            len(rules_implying_locations),
        )

        return "dunno"
    else:
        return str(start.solve(rules_by_id))

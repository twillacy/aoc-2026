import logging
import re
from collections import defaultdict
from typing import Self

import graphviz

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

    def solve(self, available_rules: dict[LocationID, set[Self]]) -> Coordinate | None:
        raise NotImplementedError

    def dependencies(self) -> set[LocationID]:
        raise NotImplementedError

    def short_str(self) -> str:
        raise NotImplementedError

    def mergeability_hash(self) -> int:
        """Focusing only on the values and not the name of this rule, compute a hash used to check if it has identical semantics to another.

        Not setting __hash__ to this because we don't want set() etc to auto-collapse these, they need some careful merging.
        """
        # We're interested in cases like this:
        # SQCG is implied by rules: ['SH is offset: -99,257 from: SQCG', 'RDFWK is offset: -99,257 from: SQCG']
        # these two rules make the same reference, so SH == RDFWK!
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

    def solve(
        self, available_rules: dict[LocationID, set[LocationRule]]
    ) -> Coordinate | None:
        return self.location

    def dependencies(self) -> set[LocationID]:
        return set()

    def short_str(self) -> str:
        return str(self)

    def mergeability_hash(self) -> int:
        return hash(self.location)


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

    def solve(
        self, available_rules: dict[LocationID, set[LocationRule]]
    ) -> Coordinate | None:
        for rule in available_rules[self.offset_from]:
            resolved_origin = rule.solve(available_rules)
            if resolved_origin is None:
                return None
            return resolved_origin + self.offset

    def dependencies(self) -> set[LocationID]:
        return set([self.offset_from])

    def short_str(self) -> str:
        return f"{self.id} from {self.offset_from}"

    def mergeability_hash(self) -> int:
        return hash((self.offset, self.offset_from))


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

    def solve(
        self, available_rules: dict[LocationID, set[LocationRule]]
    ) -> Coordinate | None:
        resolved_a = None
        resolved_b = None
        for rule in available_rules[self.a]:
            resolved_a = rule.solve(available_rules)
            if resolved_a:
                break
        for rule in available_rules[self.b]:
            resolved_b = rule.solve(available_rules)
            if resolved_b:
                break
        if resolved_a is not None and resolved_b is not None:
            return resolved_a.between(resolved_b)

    def dependencies(self) -> set[LocationID]:
        return set([self.a, self.b])

    def short_str(self) -> str:
        return f"{self.id} between {self.a} + {self.b}"

    def mergeability_hash(self) -> int:
        return hash((self.a, self.b))


class Implied(LocationRule):
    @classmethod
    def from_match(cls, match: re.Match[str]) -> Self:
        raise NotImplementedError

    def __str__(self):
        stringified_rules = [str(rule) for rule in self.implied_by]
        return f"{self.id} is implied by rules: {stringified_rules}"

    def __init__(self, id: LocationID) -> None:
        super(Implied, self).__init__(id=id)
        self.implied_by: set[LocationRule] = set()

    def add_implied_by(self, implied_by: LocationRule):
        self.implied_by.add(implied_by)

    def dependencies(self) -> set[LocationID]:
        return set([rule.id for rule in self.implied_by])

    def short_str(self) -> str:
        stringified_rules = [rule.short_str() for rule in self.implied_by]
        return f"{self.id} impl. by {stringified_rules}"

    def mergeability_hash(self) -> int:
        return hash((rule.mergeability_hash() for rule in self.implied_by))


RULES = (Exact, Offset, Between)


def main(input_data: str, sub_puzzle: int) -> str:
    rules_by_id: dict[LocationID, set[LocationRule]] = defaultdict(set)
    rules_by_mergeability: dict[int, set[LocationRule]] = defaultdict(set)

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
                rules_by_id[rule.id].add(rule)
                rules_by_mergeability[rule.mergeability_hash()].add(rule)

    for rules in rules_by_id.values():
        logger.debug("Explicit rule: %s", [str(rule) for rule in rules])
        pass

    for key, mergeable_rules in rules_by_mergeability.items():
        if len(mergeable_rules) < 2:
            continue
        logger.debug(
            "Semantically identical rules! %s: %s",
            key,
            [str(rule) for rule in mergeable_rules],
        )

    start = rules_by_id[target].copy().pop()

    if sub_puzzle == 2:
        # undefined location names -> rules that mention them
        implied_locations: dict[LocationID, Implied] = {}
        for rules in rules_by_id.values():
            for rule in rules:
                if type(rule) is Exact:
                    # can't imply anything
                    continue
                if type(rule) is Offset:
                    if rule.offset_from not in rules_by_id:
                        implied_rule = implied_locations.setdefault(
                            rule.offset_from, Implied(rule.offset_from)
                        )
                        implied_rule.add_implied_by(rule)
                if type(rule) is Between:
                    if rule.a not in rules_by_id:
                        implied_rule = implied_locations.setdefault(
                            rule.a, Implied(rule.a)
                        )
                        implied_rule.add_implied_by(rule)
                    if rule.b not in rules_by_id:
                        implied_rule = implied_locations.setdefault(
                            rule.b, Implied(rule.b)
                        )
                        implied_rule.add_implied_by(rule)

        for implied_rule in implied_locations.values():
            logger.debug(implied_rule)
            pass
        logger.debug(
            "^ Found %i locations implied somewhere but not explicitly defined",
            len(implied_locations),
        )

        graph = graphviz.Digraph(
            engine="neato", strict=True, graph_attr={"overlap": "false"}
        )

        current_wave: set[tuple[LocationRule | None, LocationRule]] = set(
            [(None, start)]
        )
        next_wave: set[tuple[LocationRule | None, LocationRule]] = set()

        visited: set[LocationID] = set()

        while True:
            while current_wave:
                parent, rule = current_wave.pop()
                # logger.debug(
                #     "processing rule %s with parent %s",
                #     rule.id,
                #     parent.id if parent else None,
                # )
                graph.node(rule.id, label=f"{rule.short_str()}")
                visited.add(rule.id)

                if parent and rule:
                    graph.edge(parent.id, rule.id)

                # logger.debug("  dependencies: %s", rule.dependencies())

                for id in rule.dependencies():
                    for new_rule in rules_by_id[id]:
                        if id not in visited:
                            next_wave.add((rule, new_rule))
                        else:
                            for dependency in new_rule.dependencies():
                                graph.edge(new_rule.id, dependency)
                    if id in implied_locations:
                        implied_location = implied_locations[id]
                        if id not in visited:
                            next_wave.add((rule, implied_location))
                        else:
                            for dependency in implied_location.dependencies():
                                graph.edge(implied_location.id, dependency)

            if not next_wave:
                break

            current_wave = next_wave
            next_wave = set()

        graph.view()

        return "dunno"
    else:
        return str(start.solve(rules_by_id))

import logging
from collections import defaultdict

from advent import LOGGER_NAME

logger = logging.getLogger(LOGGER_NAME)


def main(input_data: str, sub_puzzle: int) -> int:
    connections_by_light: dict[int, set[int]] = defaultdict(set)

    for line in input_data.splitlines():
        origin, connections = line.split("-", maxsplit=1)
        origin = int(origin)
        connections = [int(connection) for connection in connections.split(",")]

        connections_by_light[origin].update(connections)
        for connection in connections:
            connections_by_light[connection].add(origin)

    for origin in sorted(connections_by_light.keys()):
        connections = connections_by_light[origin]
        logger.debug("%i: %s", origin, sorted(connections))

    return -1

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

    corners: list[int] = []

    for origin in sorted(connections_by_light.keys()):
        connections = connections_by_light[origin]
        if len(connections) == 2:
            corners.append(origin)

    assert len(corners) == 4, (
        "Puzzle said the grid would be square, there should be four corners!"
    )

    distance_from_corner: dict[int, int] = {}

    for corner in corners:
        # flood fill distance from each corner separately and take the min
        # if we handle all corners simultaneously, iteration order gives us wrong results

        to_process: list[tuple[int, int]] = [(corner, 0)]
        processed: set[int] = set()

        while to_process:
            point, distance = to_process.pop()

            if point not in distance_from_corner:
                distance_from_corner[point] = distance
            else:
                current_distance = distance_from_corner[point]
                distance_from_corner[point] = min(current_distance, distance)

            processed.add(point)

            for neighbour in connections_by_light[point]:
                if neighbour in processed:
                    continue
                to_process.append((neighbour, distance + 1))

    furthest_distance = -1
    furthest_point = -1

    for point in sorted(distance_from_corner):
        distance = distance_from_corner[point]
        logger.debug("Point: %i, distance from corner: %i", point, distance)
        if distance > furthest_distance:
            furthest_distance = distance
            furthest_point = point

    return furthest_point

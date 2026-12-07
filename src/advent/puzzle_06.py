import json
import logging
from collections import defaultdict, Counter

import graphviz

from advent import LOGGER_NAME
from advent.main import get_puzzle_data_directory

logger = logging.getLogger(LOGGER_NAME)

Coordinate = tuple[int, int]


def draw_debug_graph(
    points_and_connections: dict[int, set[int]], distances: dict[str, dict[int, int]]
) -> None:
    graph = graphviz.Graph(
        engine="neato",
        graph_attr={"splines": "line"},
        strict=True,
    )
    for point, connections in points_and_connections.items():
        _distances = []
        for description, distance_mapping in distances.items():
            distance = distance_mapping.get(point, -999)
            _distances.append(f"{description}: {distance}")

        distances_message = "\n".join(_distances)

        graph.node(str(point), label=f"{point}\n{distances_message}")
        for connection in connections:
            graph.edge(str(point), str(connection))
    graph.view(cleanup=True)


def flood_fill_distance(seeds: list[int], map: dict[int, set[int]]) -> dict[int, int]:
    distance_from_seeds: dict[int, int] = {}

    to_process: set[tuple[int, int]] = set([(seed, 0) for seed in seeds])
    next_wave: set[tuple[int, int]] = set()
    processed: set[int] = set()

    while len(processed) < len(map):
        # logger.debug("processed: %i, total: %i, wavefront size: %i", len(processed), len(connections_by_light), len(to_process))

        while to_process:
            point, distance = to_process.pop()

            distance_from_seeds[point] = distance

            processed.add(point)

            for neighbour in map[point]:
                if neighbour in processed:
                    continue
                next_wave.add((neighbour, distance + 1))

        # search must be breadth-first to prevent incorrect results
        # (due to depth-first taking funny paths and arriving at a node from the wrong direction/much longer path)
        to_process = next_wave
        next_wave = set()

    return distance_from_seeds


def load_coordinates() -> dict[int, Coordinate]:
    """Returns the specified coordinates for part 2 of day 6."""
    # this avoids committing them to the repo as they form part of the generated input
    input_path = get_puzzle_data_directory() / "puzzle_06_supplement.json"
    with open(input_path, "r") as input_file:
        data: dict[str, dict[str, Coordinate]] = json.load(input_file)

    result = {}
    for point, coordinate in data["positions"].items():
        result[int(point)] = coordinate

    return result


def taxicab_distance(point_a: Coordinate, point_b: Coordinate) -> int:
    delta_x = point_b[0] - point_a[0]
    delta_y = point_b[1] - point_a[1]
    return abs(delta_x) + abs(delta_y)


def solve_point(distance_from_anchors: dict[Coordinate, int]):
    assert len(distance_from_anchors) >= 3, (
        "The problem is only solvable for 3 or more anchor points"
    )


def main(input_data: str, sub_puzzle: int) -> int:
    connections_by_light: dict[int, set[int]] = defaultdict(set)

    for line in input_data.splitlines():
        origin, connections = line.split("-", maxsplit=1)
        origin = int(origin)
        connections = [int(connection) for connection in connections.split(",")]

        connections_by_light[origin].update(connections)
        for connection in connections:
            connections_by_light[connection].add(origin)

    points_by_connectivity: dict[int, list[int]] = defaultdict(list)

    for point in sorted(connections_by_light.keys()):
        connections = connections_by_light[point]
        points_by_connectivity[len(connections)].append(point)

    corners: list[int] = points_by_connectivity[2]

    if len(corners) != 4:
        logger.debug("Corners: %s", corners)
        raise AssertionError

    # because the corners are guaranteed to be equidistant we can solve them all at once.
    # if they weren't, we should do one-by-one and take the minimum distance.
    distance_from_corner = flood_fill_distance(seeds=corners, map=connections_by_light)
    distances_from_anchor: dict[int, dict[int, int]] = {}

    distances_and_description: dict[str, dict[int, int]] = {}
    distances_and_description["from corners"] = distance_from_corner

    if sub_puzzle == 2:
        coordinate_anchors = load_coordinates()
        for anchor_point, coordinate in coordinate_anchors.items():
            distance_from_anchor = flood_fill_distance(
                [anchor_point], connections_by_light
            )
            distances_from_anchor[anchor_point] = distance_from_anchor
            distances_and_description[f"from {anchor_point}"] = distance_from_anchor

    furthest_distance = -1
    furthest_point = -1

    distances = Counter()
    points_by_distance: dict[int, list[int]] = defaultdict(list)

    for point in sorted(distance_from_corner):
        distance = distance_from_corner[point]

        # logger.debug("Point: %i, distance from corner: %i", point, distance)
        distances[distance] += 1
        points_by_distance[distance].append(point)

        if distance > furthest_distance:
            furthest_distance = distance
            furthest_point = point

    for distance in sorted(distances):
        # count = distances[distance]
        points = points_by_distance[distance]
        # logger.debug("# of points at distance %i: %i", distance, count)
        logger.debug("Points at distance %i: %s", distance, points)
    for connectivity in sorted(points_by_connectivity):
        points = points_by_connectivity[connectivity]
        logger.debug("# of points with connectivity %i: %i", connectivity, len(points))

    edge_length = len(points_by_connectivity[3]) / 4 + 2
    expected_total_points = edge_length * edge_length
    assert len(connections_by_light) == expected_total_points

    # running this on 6.1 empirically shows us the answer should be node 770, now to work out why we aren't getting that answer...
    # (I'm not content to type in an answer this solution didn't print)
    # draw_debug_graph(connections_by_light, distances_and_description)

    return furthest_point

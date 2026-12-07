import logging
from collections import defaultdict, Counter

import graphviz

from advent import LOGGER_NAME

logger = logging.getLogger(LOGGER_NAME)


def draw_debug_graph(
    points_and_connections: dict[int, set[int]], distance_from_corner: dict[int, int]
) -> None:
    graph = graphviz.Graph(
        engine="neato",
        graph_attr={"splines": "line"},
        strict=True,
    )
    for point, connections in points_and_connections.items():
        distance = distance_from_corner.get(point, -999)
        graph.node(str(point), label=f"{point}\ndistance: {distance}")
        for connection in connections:
            graph.edge(str(point), str(connection))
    graph.view(cleanup=True)


def main(input_data: str, sub_puzzle: int) -> int:
    connections_by_light: dict[int, set[int]] = defaultdict(set)

    for line in input_data.splitlines():
        origin, connections = line.split("-", maxsplit=1)
        origin = int(origin)
        connections = [int(connection) for connection in connections.split(",")]

        connections_by_light[origin].update(connections)
        for connection in connections:
            connections_by_light[connection].add(origin)

    all_point_ids: set[int] = set(connections_by_light.keys())
    points_by_connectivity: dict[int, list[int]] = defaultdict(list)

    for point in sorted(connections_by_light.keys()):
        connections = connections_by_light[point]
        points_by_connectivity[len(connections)].append(point)

    corners: list[int] = points_by_connectivity[2]

    if len(corners) != 4:
        logger.debug("Corners: %s", corners)
        raise AssertionError

    distance_from_corner: dict[int, int] = {}

    for corner in corners:
        # flood fill distance from each corner separately and take the min
        # if we handle all corners simultaneously, iteration order gives us wrong results

        to_process: set[tuple[int, int]] = set([(corner, 0)])
        next_wave: set[tuple[int, int]] = set()
        processed: set[int] = set()

        while len(processed) < len(connections_by_light):
            # logger.debug("processed: %i, total: %i, wavefront size: %i", len(processed), len(connections_by_light), len(to_process))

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
                    next_wave.add((neighbour, distance + 1))

            # search must be breadth-first to prevent incorrect results
            # (due to depth-first taking funny paths and arriving at a node from the wrong direction/much longer path)
            to_process = next_wave
            next_wave = set()

        assert len(processed) == len(all_point_ids)
        assert processed == all_point_ids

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
    # draw_debug_graph(connections_by_light, distance_from_corner)

    return furthest_point

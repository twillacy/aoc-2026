import copy
import json
import logging
from collections import defaultdict, Counter
from typing import Any, Generator

import graphviz

from advent import LOGGER_NAME
from advent.main import get_puzzle_data_directory

logger = logging.getLogger(LOGGER_NAME)

Coordinate = tuple[int, int]
PointID = int
Distance = int


def draw_debug_graph(
    points_and_connections: dict[PointID, set[PointID]],
    information: dict[str, dict[PointID, Any]],
) -> None:
    graph = graphviz.Graph(
        engine="neato",
        graph_attr={"splines": "line"},
        strict=True,
    )
    for point, connections in points_and_connections.items():
        details = []
        for description, info_mapping in information.items():
            info = info_mapping.get(point, None)
            if info:
                details.append(f"{description}: {info}")

        distances_message = "\n".join(details)

        graph.node(str(point), label=f"#{point}\n{distances_message}")
        for connection in connections:
            graph.edge(str(point), str(connection))
    graph.view(cleanup=True)


def flood_fill_distance(
    seeds: list[PointID], map: dict[int, set[int]]
) -> dict[PointID, Distance]:
    distance_from_seeds: dict[PointID, Distance] = {}

    to_process: set[tuple[PointID, Distance]] = set([(seed, 0) for seed in seeds])
    next_wave: set[tuple[PointID, Distance]] = set()
    processed: set[PointID] = set()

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


def load_supplement() -> tuple[dict[PointID, Coordinate], PointID]:
    """Returns the specified coordinates for part 2 of day 6."""
    # this avoids committing them to the repo as they form part of the generated input
    input_path = get_puzzle_data_directory() / "puzzle_06_supplement.json"
    with open(input_path, "r") as input_file:
        data = json.load(input_file)

    anchors = {}
    for point, coordinate in data["positions"].items():
        anchors[int(point)] = tuple(coordinate)

    return anchors, data["to_solve"]


def add_coordinate(point_a: Coordinate, point_b: Coordinate) -> Coordinate:
    return (
        point_a[0] + point_b[0],
        point_a[1] + point_b[1],
    )


def sub_coordinate(point_a: Coordinate, point_b: Coordinate) -> Coordinate:
    return (
        point_a[0] - point_b[0],
        point_a[1] - point_b[1],
    )


def taxicab_distance(point_a: Coordinate, point_b: Coordinate) -> int:
    # yep they're swapped, that's just the vector distance B - A thingy
    delta = sub_coordinate(point_a=point_b, point_b=point_a)
    return abs(delta[0]) + abs(delta[1])


def points_on_taxicab_isosurface(
    center: Coordinate, distance: Distance
) -> Generator[Coordinate]:
    if distance == 0:
        # special case, exactly one point matches, job done
        yield center
        return

    # so we know when we're done
    first_point: Coordinate = (center[0], center[1] + distance)
    current_point = first_point
    # clockwise direction
    increment: tuple[int, int] = (1, -1)

    test_distance = taxicab_distance(current_point, center)
    if test_distance != distance:
        logger.error(
            "generated invalid point! center: %s, distance %i, generated invalid point %s with invalid distance %i",
            center,
            distance,
            current_point,
            test_distance,
        )
        raise AssertionError
    yield current_point
    current_point = add_coordinate(current_point, increment)

    while current_point != first_point:
        test_distance = taxicab_distance(current_point, center)
        if test_distance != distance:
            logger.error(
                "generated invalid point! center: %s, distance %i, generated invalid point %s with invalid distance %i. current increment: %s",
                center,
                distance,
                current_point,
                test_distance,
                increment,
            )
            raise AssertionError

        yield current_point
        # direction changes: starting from top, we'll bounce at +X, -Y, -X -> home to +Y
        if current_point[0] == center[0] + distance:
            increment = (-1, -1)
        elif current_point[1] == center[1] - distance:
            increment = (-1, 1)
        elif current_point[0] == center[0] - distance:
            increment = (1, 1)

        current_point = add_coordinate(current_point, increment)


def get_candidate_points(
    distance_from_anchors: dict[Coordinate, Distance],
) -> list[Coordinate]:
    assert len(distance_from_anchors) >= 3, (
        "The problem is only solvable for 3 or more anchor points"
    )
    anchors_by_distance: dict[Distance, list[Coordinate]] = defaultdict(list)

    for anchor, distance in distance_from_anchors.items():
        anchors_by_distance[distance].append(anchor)

    closest_distance = sorted(anchors_by_distance.keys())[0]
    closest_anchor = anchors_by_distance[closest_distance][0]
    # logger.debug(
    #     "Closest anchor: %s has distance: %i", closest_anchor, closest_distance
    # )

    other_anchors = copy.deepcopy(distance_from_anchors)
    del other_anchors[closest_anchor]

    candidates: list[Coordinate] = []

    for point in points_on_taxicab_isosurface(closest_anchor, closest_distance):
        # logger.debug("Checking point on isosurface: %s", point)

        all_satisfied = True
        for anchor, expected_distance in other_anchors.items():
            test_distance = taxicab_distance(point, anchor)
            # logger.debug(
            #     "  Has distance %i from anchor %s, meanwhile is expected to have %i",
            #     test_distance,
            #     anchor,
            #     expected_distance,
            # )
            if test_distance != expected_distance:
                all_satisfied = False
                break
        if all_satisfied:
            # NOTE: previous assumption proven hugely wrong, the three isosurfaces can easily overlap for quite a long stretch.
            candidates.append(point)

    return candidates


def propagate_coordinates(
    proven_coordinates: set[Coordinate],
    proven_points: set[PointID],
    coordinates_by_point: dict[PointID, Coordinate],
    connectivity: dict[PointID, set[PointID]],
):
    # get the boundary of the proven points (any proven point with at least one unproven neighbour)
    ambiguous_wavefront: set[PointID] = set()
    for point in proven_points:
        for neighbour in connectivity[point]:
            if neighbour not in proven_points:
                ambiguous_wavefront.add(point)
                break

    logger.debug(
        "Wavefront of ambiguous points to propagate (%i): %s",
        len(ambiguous_wavefront),
        ambiguous_wavefront,
    )

    current_wave = ambiguous_wavefront
    next_wave: set[PointID] = set()

    possible_directions = set(
        (
            (0, 1),
            (1, 0),
            (0, -1),
            (-1, 0),
        )
    )

    while True:
        while current_wave:
            # this is a point who is itself proven, but has at least one neighbour we want to try and prove
            point = current_wave.pop()

            # points that we can actually use for propagation
            proven_neighbours: set[PointID] = set()
            unproven_neighbours: set[PointID] = set()
            neighbours = connectivity[point]

            for neighbour in neighbours:
                if neighbour in proven_points:
                    proven_neighbours.add(neighbour)
                else:
                    unproven_neighbours.add(neighbour)

            if not unproven_neighbours:
                continue

            logger.debug(
                "Processing point %i with unproven neighbours: %s",
                point,
                unproven_neighbours,
            )

            # this method is only viable for internal nodes, not edges or corners
            if len(neighbours) == 4 and len(unproven_neighbours) == 1:
                to_prove = unproven_neighbours.pop()
                logger.debug(
                    "Exactly one unproven neighbour, let's solve it! %i", to_prove
                )
                assert to_prove not in proven_points
                current_position = coordinates_by_point[point]
                # there's only one remaining possible coordinate, let's find it
                solved_directions = set()
                for neighbour in proven_neighbours:
                    direction = sub_coordinate(
                        coordinates_by_point[neighbour], current_position
                    )
                    solved_directions.add(direction)
                unsolved_directions = possible_directions - solved_directions
                # logger.debug("unsolved directions: %s", unsolved_directions)
                assert len(unsolved_directions) == 1
                unsolved_direction = unsolved_directions.pop()
                solved_coordinate = add_coordinate(current_position, unsolved_direction)
                assert solved_coordinate not in proven_coordinates

                logger.debug(
                    "Solved point %i to location %s!", to_prove, solved_coordinate
                )
                coordinates_by_point[to_prove] = solved_coordinate
                proven_points.add(to_prove)
                proven_coordinates.add(solved_coordinate)
                next_wave.add(to_prove)
            else:
                # see if a given neighbour can be solved by corner propagation
                for neighbour in unproven_neighbours:
                    assert neighbour not in proven_points
                    logger.debug(
                        "Testing for possible corner propagation to: %i", neighbour
                    )
                    _proven_neighbours = {
                        _neighbour
                        for _neighbour in connectivity[neighbour]
                        if _neighbour in proven_points
                    }
                    if len(_proven_neighbours) < 2:
                        continue
                    # we need to find a second-order (ie. diagonal, not directly connected) neighbour shared by two direct neighbours
                    indirect_connections_and_direct_neighbours: dict[
                        PointID, set[PointID]
                    ] = defaultdict(set)
                    for _neighbour in _proven_neighbours:
                        for indirect_neighbour in connectivity[_neighbour]:
                            if indirect_neighbour not in proven_points:
                                continue
                            indirect_connections_and_direct_neighbours[
                                indirect_neighbour
                            ].add(_neighbour)

                    solved_coordinate = None

                    for (
                        anchor_point,
                        direction_points,
                    ) in indirect_connections_and_direct_neighbours.items():
                        if len(direction_points) < 2:
                            continue
                        if len(direction_points) > 2:
                            logger.debug(
                                "Found unexpected number of directional points for solving target: %i. Anchor point: %i, direction points: %i",
                                neighbour,
                                anchor_point,
                                direction_points,
                            )
                            continue

                        logger.debug(
                            "Trying corner propagation to %i using direction points: %s and anchor %i",
                            neighbour,
                            direction_points,
                            anchor_point,
                        )

                        total_direction = (0, 0)
                        anchor_coordinate = coordinates_by_point[anchor_point]
                        for direction_point in direction_points:
                            direction = sub_coordinate(
                                coordinates_by_point[direction_point], anchor_coordinate
                            )
                            total_direction = add_coordinate(total_direction, direction)
                        solved_coordinate = add_coordinate(
                            coordinates_by_point[anchor_point], total_direction
                        )
                        break

                    if solved_coordinate is not None:
                        coordinates_by_point[neighbour] = solved_coordinate
                        proven_points.add(neighbour)
                        proven_coordinates.add(solved_coordinate)
                        next_wave.add(neighbour)

        if not next_wave:
            logger.debug("Run out of viable points, aborting!")
            break

        current_wave = next_wave
        next_wave = set()


def main(input_data: str, sub_puzzle: int) -> int | str:
    connections_by_light: dict[PointID, set[PointID]] = defaultdict(set)

    for line in input_data.splitlines():
        origin, connections = line.split("-", maxsplit=1)
        origin = int(origin)
        connections = [int(connection) for connection in connections.split(",")]

        connections_by_light[origin].update(connections)
        for connection in connections:
            connections_by_light[connection].add(origin)

    points_by_connectivity: dict[int, list[PointID]] = defaultdict(list)

    for point in sorted(connections_by_light.keys()):
        connections = connections_by_light[point]
        points_by_connectivity[len(connections)].append(point)

    corners: list[PointID] = points_by_connectivity[2]

    if len(corners) != 4:
        logger.debug("Corners: %s", corners)
        raise AssertionError

    # because the corners are guaranteed to be equidistant we can solve them all at once.
    # if they weren't, we should do one-by-one and take the minimum distance.
    distance_from_corner = flood_fill_distance(seeds=corners, map=connections_by_light)
    distances_from_anchor: dict[Coordinate, dict[int, int]] = {}

    distances_and_description: dict[str, dict[PointID, Distance]] = {}
    distances_and_description["from corners"] = distance_from_corner

    if sub_puzzle == 2:
        coordinate_anchors, point_to_solve = load_supplement()
        anchor_coordinate_to_id: dict[Coordinate, PointID] = {}
        for anchor_point, coordinate in coordinate_anchors.items():
            distance_from_anchor = flood_fill_distance(
                [anchor_point], connections_by_light
            )
            anchor_coordinate_to_id[coordinate] = anchor_point
            distances_from_anchor[coordinate] = distance_from_anchor
            distances_and_description[f"from {anchor_point}"] = distance_from_anchor

        logger.debug("anchor coordinates back to IDs: %s", anchor_coordinate_to_id)

        # to prevent reuse of verified coordinates
        proven_coordinates: set[Coordinate] = set(coordinate_anchors.values())
        proven_points: set[PointID] = set(coordinate_anchors.keys())
        # to look up the coordinates of a point later
        coordinates_by_point: dict[PointID, Coordinate] = coordinate_anchors

        processed: set[PointID] = set()
        processed.update(coordinate_anchors.keys())

        to_process: set[PointID] = set()
        for anchor_point in coordinate_anchors.keys():
            to_process.update(connections_by_light[anchor_point])

        next_wave: set[PointID] = set()

        while len(processed) < len(connections_by_light):
            # logger.debug(
            #     "processed: %i, total: %i, wavefront size: %i",
            #     len(processed),
            #     len(connections_by_light),
            #     len(to_process),
            # )

            while to_process:
                point = to_process.pop()

                distance_from_anchors: dict[Coordinate, Distance] = {}
                for anchor_coordinate, distance_map in distances_from_anchor.items():
                    distance_from_anchors[anchor_coordinate] = distance_map[point]

                candidate_points = get_candidate_points(distance_from_anchors)
                if len(candidate_points) == 1:
                    proven_location = candidate_points[0]
                    # logger.debug(
                    #     "single proven location for point %i! %s",
                    #     point,
                    #     proven_location,
                    # )
                    proven_coordinates.add(proven_location)
                    proven_points.add(point)
                    coordinates_by_point[point] = proven_location
                else:
                    # logger.debug(
                    #     "multiple candidates for point %i (%i): %s",
                    #     point,
                    #     len(candidate_points),
                    #     candidate_points,
                    # )
                    pass

                processed.add(point)

                for neighbour in connections_by_light[point]:
                    if neighbour in processed:
                        continue
                    next_wave.add(neighbour)

            # search must be breadth-first to prevent incorrect results
            # (due to depth-first taking funny paths and arriving at a node from the wrong direction/much longer path)
            to_process = next_wave
            next_wave = set()

        try:
            propagate_coordinates(
                proven_coordinates=proven_coordinates,
                proven_points=proven_points,
                coordinates_by_point=coordinates_by_point,
                connectivity=connections_by_light,
            )
        except Exception:
            # draw_debug_graph(connections_by_light, {"coord": coordinates_by_point})
            raise

        # draw_debug_graph(connections_by_light, {"coord": coordinates_by_point})

        # stubbed
        solved_coordinate: Coordinate = coordinates_by_point[point_to_solve]
        return f"{solved_coordinate[0]},{solved_coordinate[1]}"
    else:
        furthest_distance = -1
        furthest_point = -1

        distances: Counter[Distance] = Counter()
        points_by_distance: dict[Distance, list[PointID]] = defaultdict(list)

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
            logger.debug(
                "# of points with connectivity %i: %i", connectivity, len(points)
            )

        edge_length = len(points_by_connectivity[3]) / 4 + 2
        expected_total_points = edge_length * edge_length
        assert len(connections_by_light) == expected_total_points

        # draw_debug_graph(connections_by_light, distances_and_description)

        return furthest_point

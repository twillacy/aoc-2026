import inspect
import logging
from typing import cast, TypedDict

import pytest

from advent import LOGGER_NAME
from advent.puzzle_03 import Corners, Map, Square2, str_to_map

logger = logging.getLogger(LOGGER_NAME)
logger.setLevel(logging.DEBUG)


class SquareData(TypedDict):
    corners: Corners
    map: Map


squares: dict[str, SquareData] = {
    # clockwise winding, no rotation
    "clockwise-straight": {
        "corners": ((1, 0), (3, 0), (3, 2), (1, 2)),
        "map": str_to_map(
            inspect.cleandoc("""
            .#.#.
            .....
            .#.#.
            .....
            .....
        """)
        ),
    },
    # clockwise winding, slight rotation
    "clockwise-rotated": {
        "corners": ((1, 0), (3, 1), (2, 3), (0, 2)),
        "map": str_to_map(
            inspect.cleandoc("""
            .#...
            ...#.
            #....
            ..#..
            .....
        """)
        ),
    },
    # counterclockwise winding, slight rotation
    "counterclockwise-rotated": {
        "corners": ((2, 0), (0, 1), (1, 3), (3, 2)),
        "map": str_to_map(
            inspect.cleandoc("""
            ..#..
            #....
            ...#.
            .#...
            .....
        """)
        ),
    },
    # counterclockwise winding, 45 degree rotation (left corner is met first on the same row -> becomes counterclockwise)
    "counterclockwise-45-deg": {
        "corners": ((2, 0), (0, 2), (2, 4), (4, 2)),
        "map": str_to_map(
            inspect.cleandoc("""
            ..#..
            .....
            #...#
            .....
            ..#..
        """)
        ),
    },
}

invalid_map_squares: dict[str, SquareData] = {
    # clockwise winding, no rotation
    "clockwise-straight": {
        "corners": ((1, 0), (3, 0), (3, 2), (1, 2)),
        "map": str_to_map(
            inspect.cleandoc("""
            .#.#.
            .....
            .#...
            .....
            .....
        """)
        ),
    },
    # clockwise winding, slight rotation
    "clockwise-rotated": {
        "corners": ((1, 0), (3, 1), (2, 3), (0, 2)),
        "map": str_to_map(
            inspect.cleandoc("""
            .#...
            ...#.
            #....
            .....
            .....
        """)
        ),
    },
    # counterclockwise winding, slight rotation
    "counterclockwise-rotated": {
        "corners": ((2, 0), (0, 1), (1, 3), (3, 2)),
        "map": str_to_map(
            inspect.cleandoc("""
            ..#..
            #....
            ...#.
            ..#..
            .....
        """)
        ),
    },
    # counterclockwise winding, 45 degree rotation (left corner is met first on the same row -> becomes counterclockwise)
    "counterclockwise-45-deg": {
        "corners": ((2, 0), (0, 2), (2, 4), (4, 2)),
        "map": str_to_map(
            inspect.cleandoc("""
            .....
            .....
            .....
            .....
            .....
        """)
        ),
    },
}


@pytest.mark.parametrize("data_key", squares.keys())
def test_square2(data_key):
    data = squares[data_key]
    first, second, third, fourth = data["corners"]

    square = Square2(first, second)

    assert square.first_corner == first
    assert square.second_corner == second
    assert square.third_corner == third
    assert square.fourth_corner == fourth


@pytest.mark.parametrize("data_key", squares.keys())
def test_square2_with_map(data_key):
    data = squares[data_key]
    map: Map = data["map"]
    corners = cast(Corners, data["corners"])
    first, second, third, fourth = corners

    square = Square2(first, second, map=map)

    assert square.first_corner == first
    assert square.second_corner == second
    assert square.third_corner == third
    assert square.fourth_corner == fourth

    assert square.valid


@pytest.mark.parametrize("data_key", invalid_map_squares.keys())
def test_square2_with_invalid_map(data_key):
    data = invalid_map_squares[data_key]
    map: Map = data["map"]
    corners = cast(Corners, data["corners"])
    first, second, third, fourth = corners

    square = Square2(first, second, map=map)

    assert square.first_corner == first
    assert square.second_corner == second
    assert square.third_corner == third
    assert square.fourth_corner == fourth

    assert not square.valid


def test_equality():
    corners = squares["clockwise-rotated"]["corners"]

    square_clockwise = Square2(first=corners[0], second=corners[1])
    square_counterclockwise = Square2(first=corners[0], second=corners[3])

    # different winding, same corners overall
    assert square_clockwise == square_counterclockwise


def test_str_to_map():
    map = inspect.cleandoc("""
        .#...
        ...#.
        #....
        ..#..
        .....
    """)

    assert str_to_map(map) == [
        [".", "#", ".", ".", "."],
        [".", ".", ".", "#", "."],
        ["#", ".", ".", ".", "."],
        [".", ".", "#", ".", "."],
        [".", ".", ".", ".", "."],
    ]

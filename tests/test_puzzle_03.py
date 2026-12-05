import logging

import pytest

from advent import LOGGER_NAME
from advent.puzzle_03 import Coordinate, Square2

logger = logging.getLogger(LOGGER_NAME)
logger.setLevel(logging.DEBUG)


squares: dict[str, tuple[Coordinate, Coordinate, Coordinate, Coordinate]] = {
    # clockwise winding, no rotation
    "clockwise-straight": ((1, 0), (3, 0), (3, 2), (1, 2)),
    # clockwise winding, slight rotation
    "clockwise-rotated": ((1, 0), (3, 1), (2, 3), (0, 2)),
    # counterclockwise winding, slight rotation
    "counterclockwise-rotated": ((2, 0), (0, 1), (1, 3), (3, 2)),
    # counterclockwise winding, 45 degree rotation (left corner is met first on the same row -> becomes counterclockwise)
    "counterclockwise-45-deg": ((2, 0), (0, 2), (2, 4), (4, 2)),
}


@pytest.mark.parametrize("data_key", squares.keys())
def test_square2(data_key):
    first, second, third, fourth = squares[data_key]

    square = Square2(first, second)

    assert square.first_corner == first
    assert square.second_corner == second
    assert square.third_corner == third
    assert square.fourth_corner == fourth

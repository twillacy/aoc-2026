import pytest


from advent.puzzle_06 import Coordinate, taxicab_distance


@pytest.mark.parametrize(
    "point_a,point_b,distance",
    [
        ((0, 0), (3, 0), 3),
        ((0, 0), (0, 5), 5),
        ((0, 0), (-1, 0), 1),
        ((0, 0), (2, 2), 4),
        ((0, 0), (3, 5), 8),
        ((-2, -2), (3, 2), 9),
    ],
)
def test_taxicab_distance(point_a: Coordinate, point_b: Coordinate, distance: int):
    assert taxicab_distance(point_a, point_b) == distance

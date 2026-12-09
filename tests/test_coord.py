import pytest

from advent.coord import Coordinate


@pytest.mark.parametrize(
    "a,b,result",
    [
        (Coordinate(10501, 13717), Coordinate(-91, 60), Coordinate(10410, 13777)),
        (Coordinate(10606, 13707), Coordinate(17, -161), Coordinate(10623, 13546)),
    ],
)
def test_add(a: Coordinate, b: Coordinate, result: Coordinate):
    assert a + b == result

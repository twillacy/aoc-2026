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


@pytest.mark.parametrize(
    "a,b,result",
    [
        (Coordinate(0, 0), Coordinate(3, 5), Coordinate(-3, -5)),
        (Coordinate(10, 13), Coordinate(5, 4), Coordinate(5, 9)),
    ],
)
def test_sub(a: Coordinate, b: Coordinate, result: Coordinate):
    assert a - b == result


@pytest.mark.parametrize(
    "a,b,result",
    [
        (Coordinate(0, 0), Coordinate(3, 5), Coordinate(0, 0)),
        (Coordinate(0, 0), 42, Coordinate(0, 0)),
        (Coordinate(3, 1), 5, Coordinate(15, 5)),
        (Coordinate(3, 5), Coordinate(4, 2), Coordinate(12, 10)),
    ],
)
def test_mul(a: Coordinate, b: Coordinate | int | float, result: Coordinate):
    assert a * b == result


@pytest.mark.parametrize(
    "a,b,result",
    [
        (Coordinate(10623, 13546), Coordinate(10379, 13888), Coordinate(10501, 13717)),
        (Coordinate(9960, 13817), Coordinate(10410, 13777), Coordinate(10185, 13797)),
    ],
)
def test_between(a: Coordinate, b: Coordinate, result: Coordinate):
    assert a.between(b)

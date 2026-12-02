import pytest

from advent import puzzle_02


@pytest.mark.parametrize(
    "start,end,distance",
    [
        # full loop around
        (0, 0, 6),
        # forward 1
        (0, 1, 1),
        (0, 5, 5),
        # loop around to the position before
        (4, 3, 5),
    ],
)
def test_calculate_distance(start, end, distance):
    assert puzzle_02.calculate_distance(start, end) == distance

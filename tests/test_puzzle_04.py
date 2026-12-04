import pytest


from advent.puzzle_04 import partition


@pytest.mark.parametrize(
    "string,size,pad,result",
    [
        ("abc", 1, True, ["a", "b", "c"]),
        ("abc", 2, True, ["ab", "c?"]),
        ("abc", 2, False, ["ab", "c"]),
        ("abc", 3, True, ["abc"]),
        ("foobar", 2, True, ["fo", "ob", "ar"]),
        ("foobar", 10, True, ["foobar????"]),
        ("foobar", 10, False, ["foobar"]),
    ],
)
def test_partition(string, size, pad, result):
    assert list(partition(string, size, pad)) == result

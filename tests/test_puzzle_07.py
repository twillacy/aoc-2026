from advent.coord import Coordinate
from advent.puzzle_07 import Offset


def test_mergeability_hash():
    # DV is implied by rules: ['NW is offset: -102,101 from: DV', 'JPW is offset: -102,101 from: DV']
    rule_a = Offset("NW", Coordinate(-102, 101), "DV")
    rule_b = Offset("JPW", Coordinate(-102, 101), "DV")
    rule_c = Offset("FOO", Coordinate(-123, 456), "ASD")

    assert rule_a.mergeability_hash() == rule_b.mergeability_hash()
    assert rule_a.mergeability_hash() != rule_c.mergeability_hash()

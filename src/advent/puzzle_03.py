import logging

from advent import LOGGER_NAME

logger = logging.getLogger(LOGGER_NAME)

Map = list[list[str]]
Coordinate = tuple[int, int]
Corners = tuple[Coordinate, Coordinate, Coordinate, Coordinate]

TREE = "#"
NO_TREE = "."


def str_to_map(input_data: str) -> Map:
    return [list(line) for line in input_data.splitlines()]


class Square:
    def __str__(self) -> str:
        return f"Square(first={self.first_corner}, second={self.second_corner}, third={self.third_corner}, fourth={self.fourth_corner})"

    def __hash__(self) -> int:
        # we require a hash to prevent duplication of squares that share corners. firstly therefore, we need a good sorting over corners.
        # let's try top-to-bottom, left-to-right? we don't have to worry about <=, >= because corners can't occupy the same space.
        corners = list(self.corners())

        # sorts are stable, sort Y then X to achieve our goals
        #  https://docs.python.org/3/howto/sorting.html#sort-stability-and-complex-sorts
        corners.sort(key=lambda x: x[1])
        corners.sort(key=lambda x: x[0])

        return hash(tuple(corners))

    def __eq__(self, value: object) -> bool:
        if type(value) is not type(self):
            return False
        return hash(self) == hash(value)

    def __init__(
        self, first: Coordinate, second: Coordinate, map: Map | None = None
    ) -> None:
        self.map = map

        # Will always be the _topmost_ corner due to order of visiting. All other guarantees are off.
        self.first_corner: Coordinate = first

        # Can't be above, could be on the same row or lower.
        # If on the same row, must be to the right - if below, could be left or right.
        # Can't be exactly below (ie. same column) - if so, there would be a different anchor we would've met first.
        self.second_corner: Coordinate = second

        # If the second corner is to the right, the winding order is clockwise. Otherwise it's counterclockwise.
        # that tells us the possible location of the other corners:
        #
        # clockwise:
        #   .1..
        #   ...2
        #   4...
        #   ..3.
        # counterclockwise:
        #   ..1.
        #   4...
        #   ...2
        #   .3..
        self.clockwise = self.second_corner[0] > self.first_corner[0]

        offset: tuple[int, int] = (
            self.second_corner[0] - self.first_corner[0],
            self.second_corner[1] - self.first_corner[1],
        )

        if self.clockwise:
            signs = (-1, 1)
        else:
            signs = (1, -1)

        self.third_corner: Coordinate = (
            # NOTE the transposition of offset, this is important as is its sign at each step
            self.second_corner[0] + signs[0] * offset[1],
            self.second_corner[1] + signs[1] * offset[0],
        )
        self.fourth_corner: Coordinate = (
            # NOTE: interestingly the signs for the fourth corner are always negative in both winding orders
            # (maybe it relates to how the X offset will be negative for counterclockwise winding order?)
            self.third_corner[0] - offset[0],
            self.third_corner[1] - offset[1],
        )

        self.valid = self.validate()

    def corners(self) -> Corners:
        return (
            self.first_corner,
            self.second_corner,
            self.third_corner,
            self.fourth_corner,
        )

    def validate(self) -> bool:
        if not self.map:
            return False

        for corner in self.corners():
            x, y = corner

            if x < 0 or y < 0:
                # list is too forgiving about negative indexes as long as they aren't more than one length of the list :(
                # hence manual implementation of bounds checking.
                # TODO could alternatively make a custom list class that refuses out-of-bounds, seemed like more work when I looked though
                return False

            if y >= len(self.map):
                # out of bounds
                return False

            map_row = self.map[y]

            if x >= len(map_row):
                return False

            tile = map_row[x]
            if tile != TREE:
                return False

        return True


def main(input_data: str, sub_puzzle: int) -> int:
    completed_squares: set[Square] = set()

    anchors: list[Coordinate] = []

    map: Map = str_to_map(input_data)

    if sub_puzzle == 2:
        allow_rotation = True
    else:
        allow_rotation = False

    for y, map_row in enumerate(map):
        for x, tile in enumerate(map_row):
            if tile == TREE:
                coordinate = (x, y)

                for anchor in anchors:
                    if not allow_rotation and (coordinate[1] != anchor[1]):
                        # starting coords must be on the same row if we are doing non-rotated squares
                        continue

                    possible_square = Square(first=anchor, second=coordinate, map=map)
                    if possible_square.valid:
                        # use set and a suitably-designed hash so we never duplicate a square who touches the exact same 4 corners
                        completed_squares.add(possible_square)

                # last row and column can't form new squares but can finish old ones
                candidates_allowed = y != len(map_row) - 1 and x != len(map_row) - 1
                if candidates_allowed:
                    # treating anchors separately to squares solves the duplication question, since each tile is visited exactly once and can only be registered once here
                    anchors.append(coordinate)

    logger.debug(f"anchors ({len(anchors)}): {[str(anchor) for anchor in anchors]}")
    logger.debug(
        f"completed ({len(completed_squares)}): {[str(square) for square in completed_squares]}"
    )

    return len(completed_squares)

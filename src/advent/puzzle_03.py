import logging
import uuid
from typing import Self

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
    size: int | None
    top_left: Coordinate
    top_right: Coordinate | None
    bottom_left: Coordinate | None
    bottom_right: Coordinate | None
    top: int
    bottom: int | None
    left: int
    right: int | None

    def __str__(self) -> str:
        # compensate for the off-by-1 size here for readability
        size = self.size + 1 if self.size else None
        return f"Square(uuid={self.uuid.hex[:8]}, top_left={self.top_left}, top_right={self.top_right}, bottom_left={self.bottom_left}, bottom_right={self.bottom_right}, size={size})"

    def __init__(
        self,
        top_left: Coordinate,
        top_right: Coordinate | None = None,
        bottom_left: Coordinate | None = None,
        bottom_right: Coordinate | None = None,
    ):
        self.uuid = uuid.uuid1()
        self.size = None

        # we're going to scan top-to-bottom left-to-right, all squares are going to begin with a candidate here
        self.top_left = top_left
        self.top = self.top_left[1]
        self.left = self.top_left[0]

        self.top_right = top_right
        self.bottom_left = bottom_left
        self.bottom_right = bottom_right

        # validate edges
        if top_left and bottom_left:
            assert top_left[0] == bottom_left[0]
        if top_right and bottom_right:
            assert top_right[0] == bottom_right[0]
        if top_left and top_right:
            assert top_left[1] == top_right[1]
        if bottom_left and bottom_right:
            assert bottom_left[1] == bottom_right[1]

        if bottom_left:
            self.bottom = bottom_left[1]
        elif bottom_right:
            self.bottom = bottom_right[1]
        else:
            self.bottom = None

        if top_right:
            self.right = top_right[0]
        elif bottom_right:
            self.right = bottom_right[0]
        else:
            self.right = None

        if self.right:
            # starting a forked square, compute size
            self.size = self.right - self.left

        if self.bottom:
            assert self.bottom - self.top == self.size

    def is_complete(self) -> bool:
        return (
            bool(self.top_left)
            and bool(self.top_right)
            and bool(self.bottom_left)
            and bool(self.bottom_right)
        )

    def try_add(self, coordinate: Coordinate) -> tuple[Self | None, bool]:
        """Tries to add to this square.

        If that isn't possible but the change represents a possible new square, returns that.

        Also returns whether the current square was completed.
        """
        logger.debug(f"Checking coordinate {coordinate} against {self}")

        if coordinate[0] < self.left:
            logger.debug("Coordinate out-of-bounds to left, leaving")
            return None, False

        # scanning order demands that top_right will be next to form
        # that also means it defines the edge length of this square!
        if coordinate[0] > self.left and coordinate[1] == self.top:
            if self.top_right is None:
                self.top_right = coordinate
                self.right = coordinate[0]
                # off-by-1 on purpose to make computations easier, only equality matters anyway
                self.size = self.right - self.left
                logger.debug("Assigned top_right, leaving")
                return None, False
            else:
                # we can't add it to the current square but it's a viable pairing, fork!
                new_square = type(self)(top_left=self.top_left, top_right=coordinate)
                logger.debug(
                    f"Forked on top_right, leaving with new instance: {new_square}"
                )
                return new_square, False

        if not self.top_right:
            # if top_right hasn't formed by now the square is a dud
            logger.debug("Can't proceed without top_right, leaving")
            return None, False

        # bottom_left must be next to form
        if coordinate[0] == self.left and coordinate[1] > self.top:
            # deliberate off-by-1, see above
            height = coordinate[1] - self.top
            if height != self.size:
                logger.debug("Height not match size, leaving")
                return None, False

            # don't need to deal with forking for any corner other than top_right,
            # because only one square of a given size can exist at the given top_left anchor.
            # we already necessarily set the size of the given square with top_right,
            # so now there's only one of this candidate and we're just populating it.
            self.bottom_left = coordinate
            self.bottom = coordinate[1]
            logger.debug("Assigned bottom_left, leaving")
            return None, False

        # can only proceed further once all edges are defined
        if not (self.bottom is not None) and (self.right is not None):
            logger.debug("Not all edges defined, leaving")
            return None, False

        # bottom_right must be last and always completes the square
        if coordinate[0] == self.right and coordinate[1] == self.bottom:
            self.bottom_right = coordinate
            logger.debug("Assigned bottom right, leaving with completion")
            return None, True

        logger.debug("Escape hatch, leaving")
        return None, False


class Square2:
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
    completed_squares: set[Square2] = set()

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

                    possible_square = Square2(first=anchor, second=coordinate, map=map)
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

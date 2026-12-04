import logging
from typing import Generator

from advent import LOGGER_NAME

WILDCARD = "?"

CHARACTER_SET = "roygbv"

logger = logging.getLogger(LOGGER_NAME)


def partition(string: str, size: int, pad: bool = True) -> Generator[str]:
    assert size > 0

    start = 0
    end = start + size

    while start < len(string):
        fragment = string[start:end]
        if pad and len(fragment) < size:
            # pad with wildcards so each fragment is guaranteed the requested size, this'll help later for comparing them
            fragment += WILDCARD * (size - len(fragment))
        yield fragment
        start += size
        end += size


def main(input_data: str, sub_puzzle: int) -> int:
    for barcode in input_data.splitlines():
        for i in range(len(barcode)):
            fragment_size = i + 1
            # first, divide into equal-sized chunks, extending with ? if needed
            fragments = list(partition(barcode, size=fragment_size, pad=True))
            if len(fragments) > 1:
                # then transpose those, ie. so that the first item here is a tuple of the 1st letters, second item is all the 2nd letters, etc.
                # NOTE: transposition is only meaningful if we have more than one fragment.
                #  if we reached the length of the barcode, we have exactly one fragment and transposing it isn't meaningful.
                transposed = list(zip(*fragments, strict=True))
                # glue the strings back together just because it makes the output more readable,
                #  I guess everything else would behave the same since we'll exploit str being iterable anyway.
                transposed = ["".join(fragment) for fragment in transposed]
            else:
                transposed = fragments

            logger.debug("fragments: %s, transposed; %s", fragments, transposed)

    return -1

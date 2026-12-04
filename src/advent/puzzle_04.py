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
    total_instructions = 0

    barcodes = input_data.splitlines()

    if sub_puzzle == 2:
        # mega barcode!
        barcodes = ["".join(barcodes)]

    for barcode in barcodes:
        # ok real quick, check if it's an instant win with only one character
        unique = set(barcode)
        if len(unique) == 1:
            total_instructions += 1
            logger.debug("insta-win due to single-character barcode: %s", barcode)
            continue

        for i in range(len(barcode)):
            fragment_size = i + 1
            logger.debug("fragment_size: %i", fragment_size)
            # first, divide into equal-sized chunks, extending with ? if needed
            fragments = list(partition(barcode, size=fragment_size, pad=True))
            if len(fragments) > 1:
                # then transpose those, ie. so that the first item here is a tuple of the 1st letters, second item is all the 2nd letters, etc.
                # NOTE: transposition is only meaningful if we have more than one fragment.
                #  if we reached the length of the barcode, we have exactly one fragment and transposing it isn't meaningful.
                transposed = list(zip(*fragments, strict=True))
                # glue the strings back together just because it makes the output more readable,
                #  I guess everything else would behave the same since we'll exploit str being iterable anyway.
                transposed = ["".join(column) for column in transposed]
            else:
                # we couldn't find a usable substring, the pattern might as well be the full string.
                # TODO i think there's a gotcha here about trailing ? but I can't fully picture it yet, it's not as simple as rstrip().
                total_instructions += len(barcode)
                logger.debug("Bailing out on worst-case escape hatch: %s", barcode)
                break

            # we'll early-exit any time we prove this substring can't solve it
            solved = True
            # has no bearing on the answer but it would be nice to know what the solved substring was
            solution = ""
            for i, column in enumerate(transposed):
                unique = set(column)
                if len(unique) == 1:
                    # one unique character in this column, perfect match, viable solution
                    logger.debug(
                        "iteration %i, column: %s, perfect match: %s", i, column, unique
                    )
                    character = unique.pop()
                    if character == WILDCARD:
                        # be boring and sub to the first character always
                        character = CHARACTER_SET[0]
                    solution += character
                    continue
                if len(unique) == 2 and WILDCARD not in unique:
                    # two unique characters and one isn't the wildcard, conflict, bail out
                    logger.debug(
                        "iteration %i, column: %s, bail out on conflict: %s",
                        i,
                        column,
                        unique,
                    )
                    solved = False
                    break
                if len(unique) > 2:
                    # more than two unique means a conflict no matter whether wildcard is present or not, bail out
                    logger.debug(
                        "iteration %i, column: %s, bail out on conflict: %s",
                        i,
                        column,
                        unique,
                    )
                    solved = False
                    break
                # we only got here if one character is the wildcard and one isn't, dump it and use the real character
                logger.debug(
                    "iteration %i, column: %s, wildcard match: %s", i, column, unique
                )
                unique.remove(WILDCARD)
                solution += unique.pop()

            if solved:
                logger.debug(
                    "valid substring of len %i found! %s", fragment_size, solution
                )
                total_instructions += fragment_size
                break

            logger.debug("fragments: %s, transposed; %s", fragments, transposed)

    return total_instructions

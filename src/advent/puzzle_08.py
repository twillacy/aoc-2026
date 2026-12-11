import logging

from advent import LOGGER_NAME

logger = logging.getLogger(LOGGER_NAME)


def str_to_seed_indexes(string: str, seed: str) -> str:
    result = ""
    for character in string:
        index = seed.find(character)
        result += str(index)
    return result


def main(input_data: str, sub_puzzle: int) -> str:
    lines = input_data.splitlines()
    assert len(lines) == 3
    seed = lines[0].split(": ")[1]
    password_start = int(lines[1].split(": ")[1])

    if sub_puzzle == 2:
        # lol
        password_start += 100000000000000

    password_length = int(lines[2].split(": ")[1])
    required_length = password_start + password_length

    extended_seed = seed
    logger.debug("starting seed: %s", extended_seed)
    logger.debug("  as indexes: %s", str_to_seed_indexes(extended_seed, seed))

    i = 0
    while len(extended_seed) < required_length:
        extension = extended_seed[i : i * 2 + 1]
        extended_seed += extension[::-1]
        logger.debug("seed at iteration %i: %s", i, extended_seed)
        logger.debug("  as indexes: %s", str_to_seed_indexes(extended_seed, seed))
        i += 1

    return extended_seed[password_start - 1 : password_start - 1 + password_length]

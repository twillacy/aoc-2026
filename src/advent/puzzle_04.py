from typing import Generator

WILDCARD = "?"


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
            print(list(partition(barcode, size=i + 1)))

    return -1

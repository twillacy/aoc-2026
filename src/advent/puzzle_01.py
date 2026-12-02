from collections import Counter


def parse_data(input_data: str) -> list[int]:
    parsed_data = []

    for line in input_data.splitlines():
        line = line.strip()
        if not line:
            continue
        parsed_data.append(int(line))

    return parsed_data


def main(input_data: str, most_common: bool) -> int:
    counter = Counter()

    for id in parse_data(input_data):
        counter[id] += 1

    if most_common:
        descriptor = "most"
    else:
        descriptor = "least"

    _most_common = counter.most_common()

    if not most_common:
        _most_common.reverse()

    result = 1
    for id, count in _most_common[:3]:
        print(f"n {descriptor} common item ID: {id}, with {count} occurrences")
        result *= id

    print(f"Answer: {result}")
    return result

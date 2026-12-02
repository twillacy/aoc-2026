from collections import Counter


def parse_data(input_data: str) -> list[int]:
    parsed_data = []

    for line in input_data.splitlines():
        line = line.strip()
        if not line:
            continue
        parsed_data.append(int(line))

    return parsed_data


def main(input_data: str, sub_puzzle: int) -> int:
    counter = Counter()

    for id in parse_data(input_data):
        counter[id] += 1

    descriptors = {
        1: "most",
        2: "least",
    }
    descriptor = descriptors[sub_puzzle]
    
    _most_common = counter.most_common()

    if sub_puzzle == 2:
        _most_common.reverse()

    result = 1
    for id, count in _most_common[:3]:
        print(f"n {descriptor} common item ID: {id}, with {count} occurrences")
        result *= id

    print(f"Answer: {result}")
    return result

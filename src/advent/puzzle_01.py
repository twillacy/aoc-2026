example_input = [
    57,
    57,
    55,
    57,
    76,
    78,
    57,
    45,
    43,
    78,
    43,
    76,
    43,
    78,
    57,
    45,
    57,
    76,
    43,
    43,
    76,
]


def main():
    counter = {}
    for id in example_input:
        counter.setdefault(id, 0)
        counter[id] += 1

    most_common = []
    for id, count in counter.items():
        most_common.append((id, count))

    most_common.sort(key=lambda x: x[1], reverse=True)

    for i in range(3):
        id, count = most_common[i]
        print(f"{i + 1} most common item ID: {id}, with {count} occurrences")


if __name__ == "__main__":
    main()

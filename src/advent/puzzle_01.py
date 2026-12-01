def main(input_data: list[int]) -> int:
    counter = {}
    for id in input_data:
        counter.setdefault(id, 0)
        counter[id] += 1

    most_common = []
    for id, count in counter.items():
        most_common.append((id, count))

    most_common.sort(key=lambda x: x[1], reverse=True)

    top_3 = []

    for i in range(3):
        id, count = most_common[i]
        print(f"{i + 1} most common item ID: {id}, with {count} occurrences")
        top_3.append(id)

    result = 1
    for id in top_3:
        result *= id

    print(f"Answer: {result}")
    return result

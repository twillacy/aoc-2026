def main(input_data: list[int], most_common: bool) -> int:
    counter = {}
    for id in input_data:
        counter.setdefault(id, 0)
        counter[id] += 1

    ids_and_counts = []
    for id, count in counter.items():
        ids_and_counts.append((id, count))    

    ids_and_counts.sort(key=lambda x: x[1], reverse=most_common)

    top_3 = []

    if most_common:
        descriptor = "most"
    else:
        descriptor = "least"

    for i in range(3):
        id, count = ids_and_counts[i]
        print(f"{i + 1} {descriptor} common item ID: {id}, with {count} occurrences")
        top_3.append(id)

    result = 1
    for id in top_3:
        result *= id

    print(f"Answer: {result}")
    return result

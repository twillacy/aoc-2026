PATH_PATTERN = "roygbv"


def main(input_data: str, sub_puzzle: int) -> int:
    distance = 0

    for instruction in input_data:
        target_position = PATH_PATTERN.find(instruction)
        current_position = distance % 6

        delta = target_position - current_position
        if target_position <= current_position:
            # loop around
            delta += 6

        distance += delta

    print(f"Answer: {distance}")
    return distance

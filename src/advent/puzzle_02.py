PATH_PATTERN = "roygbv"


def calculate_distance(start_position: int, end_position: int) -> int:
    delta = end_position - start_position
    if end_position <= start_position:
        # loop around
        delta += 6

    return delta


def optimize_instructions(instructions, start_position):
    distance_by_instruction = {}


def main(input_data: str, sub_puzzle: int) -> int:
    instructions = input_data
    distance = 0

    if sub_puzzle == 2:
        instructions = optimize_instructions(instructions, distance)

    for instruction in input_data:
        target_position = PATH_PATTERN.find(instruction)
        current_position = distance % 6

        delta = calculate_distance(current_position, target_position)

        distance += delta

    print(f"Answer: {distance}")
    return distance

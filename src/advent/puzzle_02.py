from collections import Counter

PATH_PATTERN = "roygbv"


def calculate_distance(start_position: int, end_position: int) -> int:
    delta = end_position - start_position
    if end_position <= start_position:
        # loop around
        delta += 6

    return delta


def optimize_instructions(instructions, start_position):
    result = ""

    available_instructions = Counter(instructions)
    instructions_to_optimize = list(available_instructions.keys())
    optimized_instructions = []

    while len(optimized_instructions) < len(available_instructions):
        instruction_by_distance = {}

        for instruction in instructions_to_optimize:
            instruction_position = PATH_PATTERN.find(instruction)
            instruction_distance = calculate_distance(
                start_position, instruction_position
            )
            instruction_by_distance[instruction_distance] = instruction

        best_distance = sorted(instruction_by_distance.keys(), reverse=True)[0]
        best_instruction = instruction_by_distance[best_distance]
        optimized_instructions.append(best_instruction)
        instructions_to_optimize.remove(best_instruction)

    for instruction in optimized_instructions:
        result += instruction * available_instructions[instruction]

    return result


def main(input_data: str, sub_puzzle: int) -> int:
    instructions = input_data
    distance = 0

    if sub_puzzle == 2:
        instructions = optimize_instructions(instructions, distance)

    for instruction in instructions:
        target_position = PATH_PATTERN.find(instruction)
        current_position = distance % 6

        delta = calculate_distance(current_position, target_position)

        distance += delta

    print(f"Answer: {distance}")
    return distance

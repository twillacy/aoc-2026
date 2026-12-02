example_program = "obbvb"

PATH_PATTERN = "roygbv"

def main(input_data: str, sub_puzzle: int) -> int:    
    distance = 0
    
    for instruction in example_program:
        print(f"instruction: {instruction}")
        target_position = PATH_PATTERN.find(instruction)
        print(f"target_position: {target_position}")
        current_position = distance % 6
        current_letter = PATH_PATTERN[current_position]    
        print(f"current_local_position: {current_position} ({current_letter})")

        delta = target_position - current_position
        if target_position <= current_position:
            # loop around
            delta += 6

        print(f"delta: {delta}")

        distance += delta

        print("----")

    print(f"total_distance: {distance}")
    return distance
from typing import List


def quick_sort(values: List[int]) -> List[int]:
    if len(values) <= 1:
        return values.copy()

    pivot = values[len(values) // 2]
    lower = [value for value in values if value < pivot]
    equal = [value for value in values if value == pivot]
    higher = [value for value in values if value > pivot]
    return quick_sort(lower) + equal + quick_sort(higher)

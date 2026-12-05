
"""Sorting and searching algorithms with step-by-step execution data."""

from typing import Iterator


def sorting_steps(
    values: list[int], algorithm: str
) -> Iterator[tuple[list[int], tuple[int, ...], int, int]]:
    """
    Yield:
    current array, active indexes, comparisons, swaps/moves.
    """
    arr = values.copy()
    comparisons = 0
    moves = 0
    emitted = False

    if algorithm == "Bubble Sort":
        for i in range(len(arr)):
            for j in range(len(arr) - i - 1):
                comparisons += 1

                if arr[j] > arr[j + 1]:
                    arr[j], arr[j + 1] = arr[j + 1], arr[j]
                    moves += 1

                emitted = True
                yield arr.copy(), (j, j + 1), comparisons, moves

    elif algorithm == "Selection Sort":
        for i in range(len(arr)):
            minimum = i

            for j in range(i + 1, len(arr)):
                comparisons += 1

                if arr[j] < arr[minimum]:
                    minimum = j

                emitted = True
                yield arr.copy(), (minimum, j), comparisons, moves

            if minimum != i:
                arr[i], arr[minimum] = arr[minimum], arr[i]
                moves += 1

                emitted = True
                yield arr.copy(), (i, minimum), comparisons, moves

    elif algorithm == "Insertion Sort":
        for i in range(1, len(arr)):
            key = arr[i]
            j = i - 1

            while j >= 0:
                comparisons += 1

                emitted = True
                yield arr.copy(), (j, i), comparisons, moves

                if arr[j] > key:
                    arr[j + 1] = arr[j]
                    moves += 1

                    emitted = True
                    yield arr.copy(), (j, j + 1), comparisons, moves

                    j -= 1
                else:
                    break

            arr[j + 1] = key

            if j + 1 != i:
                moves += 1

            emitted = True
            yield arr.copy(), (j + 1,), comparisons, moves

    else:
        raise ValueError(f"Unsupported sorting algorithm: {algorithm}")

    if not emitted:
        yield arr.copy(), (), comparisons, moves

    # Always provide the final sorted state.
    yield arr.copy(), (), comparisons, moves


def search_steps(
    values: list[int], target: int, algorithm: str
) -> Iterator[tuple[tuple[int, ...], int, int | None]]:
    """
    Yield:
    active indexes, comparisons, found index.

    A found index of -1 means the target was not found.
    """
    comparisons = 0

    if algorithm == "Linear Search":
        for index, value in enumerate(values):
            comparisons += 1

            if value == target:
                yield (index,), comparisons, index
                return

            yield (index,), comparisons, None

        yield (), comparisons, -1

    elif algorithm == "Binary Search":
        left = 0
        right = len(values) - 1

        while left <= right:
            middle = (left + right) // 2
            comparisons += 1

            if values[middle] == target:
                yield (middle,), comparisons, middle
                return

            yield (middle,), comparisons, None

            if values[middle] < target:
                left = middle + 1
            else:
                right = middle - 1

        yield (), comparisons, -1

    else:
        raise ValueError(f"Unsupported search algorithm: {algorithm}")

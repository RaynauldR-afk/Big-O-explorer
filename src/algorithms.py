
"""Core searching and sorting algorithms used by the benchmark engine."""


def linear_search(values, target):
    """Return the index of target, or -1 if it is not found."""
    for index, value in enumerate(values):
        if value == target:
            return index
    return -1


def binary_search(values, target):
    """
    Search a sorted list using binary search.

    Returns the target index or -1 if it is not found.
    """
    left = 0
    right = len(values) - 1

    while left <= right:
        middle = (left + right) // 2

        if values[middle] == target:
            return middle

        if values[middle] < target:
            left = middle + 1
        else:
            right = middle - 1

    return -1



def merge_sort(values):
    """Return a sorted copy using the bottom-up merge sort algorithm."""

    result = values.copy()
    n = len(result)
    width = 1

    while width < n:
        merged = []

        for start in range(0, n, 2 * width):
            middle = min(start + width, n)
            end = min(start + 2 * width, n)

            left = result[start:middle]
            right = result[middle:end]

            i = 0
            j = 0

            while i < len(left) and j < len(right):
                if left[i] <= right[j]:
                    merged.append(left[i])
                    i += 1
                else:
                    merged.append(right[j])
                    j += 1

            merged.extend(left[i:])
            merged.extend(right[j:])

        result = merged
        width *= 2

    return result

    


def bubble_sort(values):
    """Return a sorted copy of the input using bubble sort."""
    result = values.copy()
    n = len(result)

    for i in range(n):
        swapped = False

        for j in range(0, n - i - 1):
            if result[j] > result[j + 1]:
                result[j], result[j + 1] = (
                    result[j + 1],
                    result[j],
                )
                swapped = True

        if not swapped:
            break

    return result


def hash_lookup(mapping, key):
    """Return the value associated with a key, or None if absent."""
    return mapping.get(key)

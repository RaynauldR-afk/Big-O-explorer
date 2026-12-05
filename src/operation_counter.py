"""Instrumented sorting algorithms and operation-count analysis."""

import random

import pandas as pd


ALGORITHMS = [
    "Bubble Sort",
    "Selection Sort",
    "Insertion Sort",
    "Merge Sort",
]

INPUT_PATTERNS = [
    "Random",
    "Already Sorted",
    "Reverse Sorted",
]


def _new_counters():
    """Create a fresh operation counter."""
    return {
        "comparisons": 0,
        "swaps": 0,
        "writes": 0,
        "passes": 0,
    }


def bubble_sort_counted(values):
    """Bubble sort with comparisons, swaps, writes and pass counts."""
    result = values.copy()
    counters = _new_counters()
    n = len(result)

    for i in range(n):
        counters["passes"] += 1
        swapped = False

        for j in range(n - i - 1):
            counters["comparisons"] += 1

            if result[j] > result[j + 1]:
                result[j], result[j + 1] = (
                    result[j + 1],
                    result[j],
                )
                counters["swaps"] += 1
                counters["writes"] += 2
                swapped = True

        if not swapped:
            break

    return result, counters


def selection_sort_counted(values):
    """Selection sort with operation counting."""
    result = values.copy()
    counters = _new_counters()
    n = len(result)

    for i in range(n - 1):
        counters["passes"] += 1
        minimum_index = i

        for j in range(i + 1, n):
            counters["comparisons"] += 1

            if result[j] < result[minimum_index]:
                minimum_index = j

        if minimum_index != i:
            result[i], result[minimum_index] = (
                result[minimum_index],
                result[i],
            )
            counters["swaps"] += 1
            counters["writes"] += 2

    return result, counters


def insertion_sort_counted(values):
    """Insertion sort with operation counting."""
    result = values.copy()
    counters = _new_counters()
    n = len(result)

    for i in range(1, n):
        counters["passes"] += 1
        key = result[i]
        j = i - 1

        while j >= 0:
            counters["comparisons"] += 1

            if result[j] > key:
                result[j + 1] = result[j]
                counters["writes"] += 1
                j -= 1
            else:
                break

        result[j + 1] = key
        counters["writes"] += 1

    return result, counters


def merge_sort_counted(values):
    """Bottom-up merge sort with operation counting."""
    result = values.copy()
    counters = _new_counters()

    n = len(result)
    width = 1

    while width < n:
        counters["passes"] += 1

        for start in range(0, n, 2 * width):
            middle = min(start + width, n)
            end = min(start + 2 * width, n)

            left = result[start:middle]
            right = result[middle:end]

            i = 0
            j = 0
            merged = []

            while i < len(left) and j < len(right):
                counters["comparisons"] += 1

                if left[i] <= right[j]:
                    merged.append(left[i])
                    i += 1
                else:
                    merged.append(right[j])
                    j += 1

                counters["writes"] += 1

            while i < len(left):
                merged.append(left[i])
                i += 1
                counters["writes"] += 1

            while j < len(right):
                merged.append(right[j])
                j += 1
                counters["writes"] += 1

            result[start:end] = merged

        width *= 2

    return result, counters


SORTING_FUNCTIONS = {
    "Bubble Sort": bubble_sort_counted,
    "Selection Sort": selection_sort_counted,
    "Insertion Sort": insertion_sort_counted,
    "Merge Sort": merge_sort_counted,
}


def generate_dataset(size, pattern="Random", seed=42):
    """Generate a reproducible dataset for algorithm experiments."""
    if size < 0:
        raise ValueError("Input size cannot be negative.")

    if pattern not in INPUT_PATTERNS:
        raise ValueError("Unsupported input pattern.")

    if pattern == "Already Sorted":
        return list(range(size))

    if pattern == "Reverse Sorted":
        return list(range(size, 0, -1))

    generator = random.Random(seed)

    return [
        generator.randint(0, max(1, size * 10))
        for _ in range(size)
    ]


def count_operations(values, algorithm):
    """Run one instrumented sorting algorithm."""
    if algorithm not in SORTING_FUNCTIONS:
        raise ValueError(f"Unsupported algorithm: {algorithm}")

    return SORTING_FUNCTIONS[algorithm](values)


def analyze_operations(
    input_sizes,
    algorithms=None,
    pattern="Random",
    repeats=3,
    seed=42,
):
    """Compare operation counts across sizes and sorting algorithms."""
    if not input_sizes:
        raise ValueError("Provide at least one input size.")

    if any(
        not isinstance(size, int) or isinstance(size, bool) or size < 0
        for size in input_sizes
    ):
        raise ValueError("Input sizes must be non-negative integers.")

    if repeats < 1:
        raise ValueError("Repeats must be at least 1.")

    if pattern not in INPUT_PATTERNS:
        raise ValueError("Unsupported input pattern.")

    if algorithms is None:
        algorithms = ALGORITHMS.copy()

    if not algorithms:
        raise ValueError("Select at least one algorithm.")

    if len(set(algorithms)) != len(algorithms):
        raise ValueError("Duplicate algorithms are not allowed.")

    for algorithm in algorithms:
        if algorithm not in SORTING_FUNCTIONS:
            raise ValueError(f"Unsupported algorithm: {algorithm}")

    rows = []

    for size in sorted(set(input_sizes)):
        for repetition in range(repeats):
            dataset = generate_dataset(
                size=size,
                pattern=pattern,
                seed=seed + repetition + size,
            )

            for algorithm in algorithms:
                sorted_values, counters = count_operations(
                    dataset,
                    algorithm,
                )

                if sorted_values != sorted(dataset):
                    raise RuntimeError(
                        f"{algorithm} returned an incorrect result."
                    )

                rows.append({
                    "input_size": size,
                    "algorithm": algorithm,
                    "pattern": pattern,
                    "comparisons": counters["comparisons"],
                    "swaps": counters["swaps"],
                    "writes": counters["writes"],
                    "passes": counters["passes"],
                    "total_operations": (
                        counters["comparisons"] + counters["writes"]
                    ),
                })

    results = pd.DataFrame(rows)

    summary = (
        results
        .groupby(
            ["input_size", "algorithm", "pattern"],
            as_index=False,
        )
        .agg({
            "comparisons": "mean",
            "swaps": "mean",
            "writes": "mean",
            "passes": "mean",
            "total_operations": "mean",
        })
    )

    summary = summary.rename(columns={
        "comparisons": "mean_comparisons",
        "swaps": "mean_swaps",
        "writes": "mean_writes",
        "passes": "mean_passes",
        "total_operations": "mean_total_operations",
    })

    return summary
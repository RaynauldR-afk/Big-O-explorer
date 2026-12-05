
"""Fair side-by-side sorting benchmarks using identical input datasets."""

import random
import statistics
import time

import pandas as pd

from src.algorithms import bubble_sort, merge_sort


def insertion_sort(values):
    """Return a sorted copy using insertion sort."""
    result = values.copy()

    for i in range(1, len(result)):
        key = result[i]
        j = i - 1

        while j >= 0 and result[j] > key:
            result[j + 1] = result[j]
            j -= 1

        result[j + 1] = key

    return result


SORTING_ALGORITHMS = {
    "Merge Sort": merge_sort,
    "Bubble Sort": bubble_sort,
    "Insertion Sort": insertion_sort,
}


def run_algorithm_race(
    sizes=None,
    repeats=3,
    algorithms=None,
    seed=42,
):
    """
    Benchmark sorting algorithms using the same generated input
    for each algorithm at each input size.

    Returns a DataFrame containing median runtime in milliseconds.
    """
    if sizes is None:
        sizes = [100, 250, 500, 1000]

    if algorithms is None:
        algorithms = list(SORTING_ALGORITHMS.keys())

    if not sizes or any(not isinstance(n, int) or n < 1 for n in sizes):
        raise ValueError("Input sizes must be positive integers.")

    if len(set(sizes)) != len(sizes):
        raise ValueError("Input sizes must be unique.")

    if not isinstance(repeats, int) or repeats < 1 or repeats > 20:
        raise ValueError("Repeats must be between 1 and 20.")

    if not algorithms:
        raise ValueError("Select at least one algorithm.")

    unknown = set(algorithms) - set(SORTING_ALGORITHMS)
    if unknown:
        raise ValueError(f"Unknown algorithms: {sorted(unknown)}")

    if "Bubble Sort" in algorithms and max(sizes) > 5000:
        raise ValueError("Bubble Sort is limited to 5,000 elements.")

    if "Insertion Sort" in algorithms and max(sizes) > 10000:
        raise ValueError("Insertion Sort is limited to 10,000 elements.")

    rng = random.Random(seed)
    rows = []

    for size in sorted(sizes):
        # Generate one dataset shared by every algorithm at this size.
        dataset = [rng.randint(0, size * 10) for _ in range(size)]

        expected = sorted(dataset)

        for algorithm_name in algorithms:
            function = SORTING_ALGORITHMS[algorithm_name]
            samples = []

            for _ in range(repeats):
                started = time.perf_counter()
                result = function(dataset.copy())
                elapsed_ms = (time.perf_counter() - started) * 1000

                if result != expected:
                    raise RuntimeError(
                        f"{algorithm_name} returned an incorrect result."
                    )

                samples.append(elapsed_ms)

            rows.append({
                "algorithm": algorithm_name,
                "input_size": size,
                "median_time_ms": statistics.median(samples),
                "mean_time_ms": statistics.mean(samples),
                "min_time_ms": min(samples),
                "max_time_ms": max(samples),
                "repeats": repeats,
            })

    return pd.DataFrame(rows)

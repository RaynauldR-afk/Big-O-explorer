
"""Measure peak Python memory usage of sorting algorithms."""

import gc
import random
import statistics
import tracemalloc

import pandas as pd

from src.race import SORTING_ALGORITHMS


def measure_peak_memory(function, values):
    """
    Measure peak additional traced memory used by a function.

    The input list is prepared before tracing so the measurement
    focuses on allocations made while the algorithm executes.
    """
    if not callable(function):
        raise TypeError("function must be callable.")

    if not isinstance(values, list):
        raise TypeError("values must be a list.")

    gc.collect()

    if tracemalloc.is_tracing():
        raise RuntimeError(
            "Another memory measurement is already running."
        )

    tracemalloc.start()

    try:
        baseline_current, _ = tracemalloc.get_traced_memory()

        result = function(values)

        current_memory, peak_memory = tracemalloc.get_traced_memory()

        peak_additional_bytes = max(
            0,
            peak_memory - baseline_current,
        )

        return {
            "result": result,
            "current_memory_bytes": max(
                0,
                current_memory - baseline_current,
            ),
            "peak_memory_bytes": peak_additional_bytes,
            "peak_memory_mb": peak_additional_bytes / (1024 ** 2),
        }

    finally:
        tracemalloc.stop()


def run_memory_analysis(
    sizes=None,
    repeats=3,
    algorithms=None,
    seed=42,
):
    """
    Compare peak memory usage across sorting algorithms.

    Each algorithm receives the same generated dataset for a
    particular input size. Reported memory is median peak memory.
    """
    if sizes is None:
        sizes = [100, 250, 500, 1000, 2000]

    if algorithms is None:
        algorithms = list(SORTING_ALGORITHMS.keys())

    if not sizes:
        raise ValueError("Provide at least one input size.")

    if any(
        not isinstance(size, int) or isinstance(size, bool) or size < 1
        for size in sizes
    ):
        raise ValueError("Input sizes must be positive integers.")

    if len(set(sizes)) != len(sizes):
        raise ValueError("Input sizes must be unique.")

    if not isinstance(repeats, int) or isinstance(repeats, bool):
        raise ValueError("Repeats must be an integer.")

    if not 1 <= repeats <= 10:
        raise ValueError("Repeats must be between 1 and 10.")

    if not algorithms:
        raise ValueError("Select at least one algorithm.")

    if len(set(algorithms)) != len(algorithms):
        raise ValueError("Algorithm selections must be unique.")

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
        dataset = [
            rng.randint(0, size * 10)
            for _ in range(size)
        ]

        expected = sorted(dataset)

        for algorithm_name in algorithms:
            function = SORTING_ALGORITHMS[algorithm_name]
            memory_samples = []

            for _ in range(repeats):
                # Prepare the input before memory tracing starts.
                algorithm_input = dataset.copy()

                measurement = measure_peak_memory(
                    function,
                    algorithm_input,
                )

                if measurement["result"] != expected:
                    raise RuntimeError(
                        f"{algorithm_name} returned an incorrect result."
                    )

                memory_samples.append(
                    measurement["peak_memory_bytes"]
                )

            median_bytes = statistics.median(memory_samples)

            rows.append({
                "algorithm": algorithm_name,
                "input_size": size,
                "median_peak_memory_bytes": median_bytes,
                "median_peak_memory_kb": median_bytes / 1024,
                "median_peak_memory_mb": median_bytes / (1024 ** 2),
                "repeats": repeats,
            })

    return pd.DataFrame(rows)

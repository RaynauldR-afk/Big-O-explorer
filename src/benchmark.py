"""Repeatable, bounded micro-benchmarks for demonstration purposes."""
import random
import statistics
import time
import pandas as pd

from src.algorithms import (
    linear_search, binary_search, hash_lookup, merge_sort, bubble_sort
)

ALGORITHMS = {
    "Linear search": linear_search,
    "Binary search": binary_search,
    "Hash lookup": hash_lookup,
    "Merge sort": merge_sort,
    "Bubble sort": bubble_sort,
}

def _run_once(algorithm, n):
    values = list(range(n))
    target = n - 1
    if algorithm == "Linear search":
        return linear_search, (values, target)
    if algorithm == "Binary search":
        return binary_search, (values, target)
    if algorithm == "Hash lookup":
        mapping = {value: value for value in values}
        return hash_lookup, (mapping, target)
    random_values = values[:]
    random.shuffle(random_values)
    if algorithm == "Merge sort":
        return merge_sort, (random_values,)
    if algorithm == "Bubble sort":
        return bubble_sort, (random_values,)
    raise ValueError(f"Unknown algorithm: {algorithm}")

def benchmark_algorithm(algorithm: str, start_n: int = 500, count: int = 5, repeats: int = 3):
    if algorithm not in ALGORITHMS:
        raise ValueError("Unsupported algorithm selected.")
    sizes = [int(start_n * (2 ** i)) for i in range(count)]
    if algorithm == "Bubble sort" and max(sizes) > 5000:
        raise ValueError("Bubble sort is limited to 5,000 elements. Reduce the starting size or number of sizes.")
    if max(sizes) > 200_000:
        raise ValueError("Maximum input size is 200,000 for this demo.")

    rows = []
    for n in sizes:
        samples = []
        for _ in range(repeats):
            function, args = _run_once(algorithm, n)
            started = time.perf_counter()
            function(*args)
            samples.append((time.perf_counter() - started) * 1000)
        rows.append({
            "algorithm": algorithm,
            "input_size": n,
            "mean_time_ms": statistics.mean(samples),
            "std_time_ms": statistics.stdev(samples) if len(samples) > 1 else 0.0,
            "repeats": repeats,
        })
    return pd.DataFrame(rows)

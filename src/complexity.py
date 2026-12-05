
"""Theoretical operation-growth models for common Big-O classes."""

import math

COMPLEXITIES = {
    "O(1)": "Constant",
    "O(log n)": "Logarithmic",
    "O(n)": "Linear",
    "O(n log n)": "Linearithmic",
    "O(n²)": "Quadratic",
    "O(n³)": "Cubic",
    "O(2ⁿ)": "Exponential",
    "O(n!)": "Factorial",
}


def theoretical_operations(complexity: str, n: int) -> float:
    """Return representative operation counts as floats."""

    n = max(1, int(n))

    if complexity == "O(1)":
        return 1.0

    if complexity == "O(log n)":
        return math.log2(n)

    if complexity == "O(n)":
        return float(n)

    if complexity == "O(n log n)":
        return n * math.log2(n)

    if complexity == "O(n²)":
        return float(n ** 2)

    if complexity == "O(n³)":
        return float(n ** 3)

    if complexity == "O(2ⁿ)":
        return math.exp2(n)

    if complexity == "O(n!)":
        return math.exp(math.lgamma(n + 1))

    raise ValueError(f"Unsupported complexity class: {complexity}")

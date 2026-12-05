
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

DESCRIPTIONS = {
    "O(1)": "Execution work remains approximately constant regardless of input size.",
    "O(log n)": "Work grows slowly because each step reduces the remaining search space.",
    "O(n)": "Work increases proportionally with the number of input elements.",
    "O(n log n)": "Combines linear processing with logarithmic division or organization.",
    "O(n²)": "Work grows quadratically, commonly due to two nested loops.",
    "O(n³)": "Work grows cubically, often due to three nested loops.",
    "O(2ⁿ)": "Work doubles with every additional input element.",
    "O(n!)": "Work grows factorially, as in generating every possible permutation.",
}

EXAMPLES = {
    "O(1)": "Array indexing, average-case hash lookup",
    "O(log n)": "Binary search on sorted data",
    "O(n)": "Linear search",
    "O(n log n)": "Merge sort",
    "O(n²)": "Bubble sort, selection sort",
    "O(n³)": "Naive matrix multiplication",
    "O(2ⁿ)": "Generating all subsets",
    "O(n!)": "Generating all permutations",
}

# A finite cap prevents float overflow and keeps the chart Arrow-compatible.
MAX_OPERATIONS = 1e300


def theoretical_operations(complexity: str, n: int) -> float:
    """Return a representative, finite operation-growth estimate."""

    n = max(1, int(n))

    if complexity == "O(1)":
        result = 1.0
    elif complexity == "O(log n)":
        result = math.log2(n)
    elif complexity == "O(n)":
        result = float(n)
    elif complexity == "O(n log n)":
        result = n * math.log2(n)
    elif complexity == "O(n²)":
        result = float(n) ** 2
    elif complexity == "O(n³)":
        result = float(n) ** 3
    elif complexity == "O(2ⁿ)":
        exponent = n * math.log(2)
        result = math.exp(min(exponent, math.log(MAX_OPERATIONS)))
    elif complexity == "O(n!)":
        log_result = math.lgamma(n + 1)
        result = math.exp(min(log_result, math.log(MAX_OPERATIONS)))
    else:
        raise ValueError(f"Unsupported complexity class: {complexity}")

    return min(float(result), MAX_OPERATIONS)

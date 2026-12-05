
import pytest

from src.memory_profiler import (
    measure_peak_memory,
    run_memory_analysis,
)


def test_measure_peak_memory_returns_expected_fields():

    def example_algorithm(values):
        return sorted(values)

    result = measure_peak_memory(
        example_algorithm,
        [5, 2, 4, 1, 3],
    )

    assert result["result"] == [1, 2, 3, 4, 5]

    assert result["peak_memory_bytes"] >= 0

    assert result["peak_memory_mb"] >= 0

    assert "current_memory_bytes" in result


def test_memory_analysis_returns_expected_columns():

    results = run_memory_analysis(
        sizes=[10, 20],
        repeats=2,
        algorithms=["Merge Sort", "Insertion Sort"],
    )

    assert len(results) == 4

    assert {
        "algorithm",
        "input_size",
        "median_peak_memory_bytes",
        "median_peak_memory_kb",
        "median_peak_memory_mb",
        "repeats",
    }.issubset(results.columns)


def test_memory_analysis_runs_all_algorithms():

    results = run_memory_analysis(
        sizes=[15],
        repeats=1,
    )

    assert set(results["algorithm"]) == {
        "Merge Sort",
        "Bubble Sort",
        "Insertion Sort",
    }


def test_memory_analysis_rejects_invalid_sizes():

    with pytest.raises(ValueError):
        run_memory_analysis(sizes=[10, 0])


def test_memory_analysis_rejects_duplicate_sizes():

    with pytest.raises(ValueError):
        run_memory_analysis(sizes=[10, 10])


def test_memory_analysis_rejects_unknown_algorithm():

    with pytest.raises(ValueError):
        run_memory_analysis(
            sizes=[10],
            algorithms=["Quick Sort"],
        )


def test_memory_analysis_rejects_invalid_repeats():

    with pytest.raises(ValueError):
        run_memory_analysis(
            sizes=[10],
            repeats=0,
        )


def test_memory_analysis_rejects_large_bubble_sort():

    with pytest.raises(ValueError):
        run_memory_analysis(
            sizes=[6000],
            algorithms=["Bubble Sort"],
        )

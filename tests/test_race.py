
import pytest

from src.race import (
    SORTING_ALGORITHMS,
    insertion_sort,
    run_algorithm_race,
)


def test_insertion_sort():
    values = [9, 3, 7, 1, 5]

    assert insertion_sort(values) == [1, 3, 5, 7, 9]
    assert values == [9, 3, 7, 1, 5]


def test_race_returns_expected_columns():
    results = run_algorithm_race(
        sizes=[10, 20],
        repeats=2,
        algorithms=["Merge Sort", "Insertion Sort"],
    )

    assert len(results) == 4
    assert {
        "algorithm",
        "input_size",
        "median_time_ms",
        "mean_time_ms",
        "min_time_ms",
        "max_time_ms",
        "repeats",
    }.issubset(results.columns)


def test_race_runs_all_sorting_algorithms():
    results = run_algorithm_race(
        sizes=[15],
        repeats=1,
    )

    assert set(results["algorithm"]) == set(SORTING_ALGORITHMS)
    assert all(results["median_time_ms"] >= 0)


def test_race_rejects_unknown_algorithm():
    with pytest.raises(ValueError):
        run_algorithm_race(
            sizes=[10],
            algorithms=["Quick Sort"],
        )


def test_race_rejects_invalid_repeat_count():
    with pytest.raises(ValueError):
        run_algorithm_race(
            sizes=[10],
            repeats=0,
        )


def test_race_limits_bubble_sort():
    with pytest.raises(ValueError):
        run_algorithm_race(
            sizes=[6000],
            algorithms=["Bubble Sort"],
        )

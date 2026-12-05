import pytest

from src.operation_counter import (
    ALGORITHMS,
    analyze_operations,
    count_operations,
    generate_dataset,
)


@pytest.mark.parametrize("algorithm", ALGORITHMS)
def test_all_algorithms_sort_correctly(algorithm):
    values = [9, 3, 7, 1, 5, 2]

    result, counters = count_operations(values, algorithm)

    assert result == sorted(values)
    assert counters["comparisons"] >= 0
    assert counters["swaps"] >= 0
    assert counters["writes"] >= 0
    assert counters["passes"] >= 0


@pytest.mark.parametrize("algorithm", ALGORITHMS)
def test_algorithms_handle_empty_input(algorithm):
    result, counters = count_operations([], algorithm)

    assert result == []
    assert counters["comparisons"] == 0
    assert counters["swaps"] == 0
    assert counters["writes"] == 0
    assert counters["passes"] == 0


@pytest.mark.parametrize("algorithm", ALGORITHMS)
def test_algorithms_handle_single_element(algorithm):
    result, counters = count_operations([42], algorithm)

    assert result == [42]
    assert counters["comparisons"] == 0


def test_bubble_sort_counts_comparisons():
    result, counters = count_operations(
        [1, 2, 3],
        "Bubble Sort",
    )

    assert result == [1, 2, 3]
    assert counters["comparisons"] == 2
    assert counters["swaps"] == 0


def test_selection_sort_counts_comparisons():
    result, counters = count_operations(
        [3, 2, 1],
        "Selection Sort",
    )

    assert result == [1, 2, 3]
    assert counters["comparisons"] == 3


def test_unsupported_algorithm_raises_error():
    with pytest.raises(ValueError):
        count_operations([3, 1, 2], "Quick Sort")


def test_dataset_generation_is_reproducible():
    first = generate_dataset(20, "Random", seed=10)
    second = generate_dataset(20, "Random", seed=10)

    assert first == second


def test_sorted_dataset_generation():
    assert generate_dataset(5, "Already Sorted") == [
        0, 1, 2, 3, 4
    ]


def test_reverse_dataset_generation():
    assert generate_dataset(5, "Reverse Sorted") == [
        5, 4, 3, 2, 1
    ]


def test_analysis_returns_expected_columns():
    results = analyze_operations(
        input_sizes=[10, 20],
        algorithms=["Bubble Sort", "Merge Sort"],
        pattern="Random",
        repeats=2,
    )

    expected_columns = {
        "input_size",
        "algorithm",
        "pattern",
        "mean_comparisons",
        "mean_swaps",
        "mean_writes",
        "mean_passes",
        "mean_total_operations",
    }

    assert expected_columns.issubset(results.columns)
    assert len(results) == 4


def test_total_operations_equals_comparisons_plus_writes():
    results = analyze_operations(
        input_sizes=[10],
        algorithms=["Bubble Sort"],
        repeats=1,
    )

    row = results.iloc[0]

    assert row["mean_total_operations"] == (
        row["mean_comparisons"] + row["mean_writes"]
    )


def test_analysis_rejects_invalid_input_size():
    with pytest.raises(ValueError):
        analyze_operations(
            input_sizes=[10, -5],
            algorithms=["Bubble Sort"],
        )


def test_analysis_rejects_zero_repeats():
    with pytest.raises(ValueError):
        analyze_operations(
            input_sizes=[10],
            algorithms=["Bubble Sort"],
            repeats=0,
        )


def test_analysis_rejects_empty_algorithm_selection():
    with pytest.raises(ValueError):
        analyze_operations(
            input_sizes=[10],
            algorithms=[],
        )
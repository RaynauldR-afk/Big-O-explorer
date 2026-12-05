
import pytest

from src.playground_algorithms import sorting_steps, search_steps


@pytest.mark.parametrize(
    "algorithm",
    ["Bubble Sort", "Selection Sort", "Insertion Sort"],
)
def test_sorting_algorithms(algorithm):
    values = [9, 3, 7, 1, 5, 2]

    frames = list(sorting_steps(values, algorithm))

    assert frames[-1][0] == [1, 2, 3, 5, 7, 9]
    assert frames[-1][2] >= 0
    assert frames[-1][3] >= 0

    # Original data should remain unchanged.
    assert values == [9, 3, 7, 1, 5, 2]


@pytest.mark.parametrize(
    "algorithm",
    ["Linear Search", "Binary Search"],
)
def test_search_finds_target(algorithm):
    values = [2, 5, 8, 12, 16, 23]

    steps = list(search_steps(values, 12, algorithm))

    assert steps[-1][2] == 3


@pytest.mark.parametrize(
    "algorithm",
    ["Linear Search", "Binary Search"],
)
def test_search_reports_missing_target(algorithm):
    values = [2, 5, 8, 12, 16, 23]

    steps = list(search_steps(values, 99, algorithm))

    assert steps[-1][2] == -1

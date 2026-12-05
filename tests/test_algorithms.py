from src.algorithms import linear_search, binary_search, merge_sort, bubble_sort, hash_lookup

def test_linear_search():
    assert linear_search([4, 7, 9], 7) == 1
    assert linear_search([4, 7, 9], 3) == -1

def test_binary_search():
    assert binary_search([1, 3, 5, 7], 5) == 2
    assert binary_search([1, 3, 5, 7], 4) == -1

def test_sorts():
    values = [5, 1, 4, 2, 8]
    assert merge_sort(values) == sorted(values)
    assert bubble_sort(values) == sorted(values)

def test_hash_lookup():
    assert hash_lookup({"kenya": "Nairobi"}, "kenya") == "Nairobi"
    assert hash_lookup({}, "missing") is None

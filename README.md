# Big-O Explorer

An interactive Python application for learning algorithm complexity, benchmarking real implementations, and experimenting with a simple machine-learning runtime estimator.

## Features

- Visualizes representative growth curves for O(1), O(log n), O(n), O(n log n), O(n²), O(n³), O(2ⁿ), and O(n!).
- Benchmarks linear search, binary search, hash lookup, merge sort, and bubble sort.
- Repeats measurements and reports mean and standard deviation.
- Exports benchmark results to CSV.
- Trains a Random Forest regression model on benchmark observations to estimate runtime.
- Includes unit tests and a modular project structure.

## Tech stack

Python, Streamlit, Pandas, NumPy, Plotly, scikit-learn, pytest.

## Requirements

- Python 3.10 or newer
- VS Code (recommended)

## Windows setup (PowerShell)

```powershell
# 1. Move into the project folder
cd "path\to\big-o-explorer"

# 2. Create a virtual environment
py -m venv .venv

# 3. Activate it
.\.venv\Scripts\Activate.ps1

# If PowerShell blocks activation, run this for the current terminal:
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1

# 4. Install dependencies
python -m pip install --upgrade pip
pip install -r requirements.txt

# 5. Create your local environment file
Copy-Item .env.example .env

# 6. Run the application
streamlit run app.py
```

Streamlit will print a local URL, usually `http://localhost:8501`. Open that URL in your browser.

## Run tests

In a second terminal, activate the virtual environment and run:

```powershell
pytest -v
```

## Understanding the benchmark results

A benchmark measures elapsed wall-clock time on your computer. Results are affected by CPU load, Python version, input distribution, caching, and other system factors. Run several repeats and compare trends rather than treating one measurement as definitive.

The theoretical chart is deliberately separate from measured runtime. Big-O describes asymptotic growth and ignores constant factors; a measured benchmark describes one implementation on one machine.

The runtime predictor is an educational Random Forest regression model trained on the currently selected benchmark results. With only a few observations, its predictions are illustrative and may not generalize, especially outside the measured input range. It does not discover a proven Big-O class.

## Complexity reference

| Complexity | Typical example |
|---|---|
| O(1) | Array index access / average hash lookup |
| O(log n) | Binary search on sorted data |
| O(n) | Linear search |
| O(n log n) | Merge sort |
| O(n²) | Bubble sort (worst case) |
| O(n³) | Three nested loops |
| O(2ⁿ) | Enumerating all subsets |
| O(n!) | Generating all permutations |

## Project structure

```text
big-o-explorer/
├── app.py
├── src/
│   ├── algorithms.py
│   ├── benchmark.py
│   ├── complexity.py
│   └── ml/
│       └── predictor.py
├── tests/
│   └── test_algorithms.py
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## Future engineering extensions

1. Add space-complexity experiments using `tracemalloc`.
2. Add algorithm comparison reports and downloadable HTML charts.
3. Add operation counters to separate algorithmic work from hardware timing.
4. Add benchmark history persistence with SQLite.
5. Add CI with GitHub Actions to run tests on every push.
6. Add API endpoints with FastAPI for remote benchmark execution.

## License

MIT. Add a `LICENSE` file if you intend to distribute this project publicly under the MIT License.

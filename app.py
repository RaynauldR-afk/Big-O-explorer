import os
import streamlit as st
import pandas as pd
import plotly.express as px
from dotenv import load_dotenv

from src.complexity import COMPLEXITIES, theoretical_operations
from src.benchmark import benchmark_algorithm
from src.ml.predictor import train_runtime_predictor, predict_runtime

load_dotenv()

st.set_page_config(page_title="Big-O Explorer", page_icon="📈", layout="wide")
st.title("📈 Big-O Explorer")
st.caption("Explore algorithm growth, benchmark real implementations, and predict runtime from measured data.")

with st.sidebar:
    st.header("Experiment settings")
    selected = st.multiselect(
        "Complexity classes",
        list(COMPLEXITIES.keys()),
        default=["O(1)", "O(log n)", "O(n)", "O(n log n)", "O(n²)", "O(2ⁿ)"]
    )
    max_n = st.select_slider("Maximum input size (theoretical chart)", options=[10, 50, 100, 500, 1_000, 5_000, 10_000], value=1_000)
    st.divider()
    st.markdown("**Benchmark safety limits**")
    st.caption("Quadratic algorithms are capped to prevent very long runs.")

tab1, tab2, tab3, tab4 = st.tabs(["Complexity Explorer", "Live Benchmarks", "ML Runtime Predictor", "Learning Notes"])

with tab1:
    st.subheader("How operation counts grow")
    sizes = sorted(set([1, 2, 5, 10] + [int(max_n * x / 10) for x in range(1, 11)]))
    rows = []
    for name in selected:
        for n in sizes:
            rows.append({"Input size (n)": n, "Estimated operations": theoretical_operations(name, n), "Complexity": name})
    if rows:
        df = pd.DataFrame(rows)
        fig = px.line(df, x="Input size (n)", y="Estimated operations", color="Complexity",
                      log_y=True, markers=True, title="Theoretical growth (logarithmic y-axis)")
        st.plotly_chart(fig, use_container_width=True)
        # Convert all values into Arrow-compatible floating-point data
        pivot_df = df.pivot(
            index="Input size (n)",
            columns="Complexity",
            values="Estimated operations"
        )

        pivot_df = pivot_df.astype("float64")

        st.dataframe(
            pivot_df,
            use_container_width=True
        )
    else:
        st.info("Select at least one complexity class.")

    st.info("These curves are mathematical growth models, not measured seconds. Constants and hardware are intentionally excluded.")

with tab2:
    st.subheader("Benchmark actual Python implementations")
    algorithm = st.selectbox(
        "Algorithm",
        ["Linear search", "Binary search", "Hash lookup", "Merge sort", "Bubble sort"]
    )
    col1, col2 = st.columns(2)
    with col1:
        start_n = st.number_input("Starting input size", min_value=100, max_value=20_000, value=500, step=100)
    with col2:
        repeats = st.number_input("Repeats per size", min_value=1, max_value=7, value=3)
    sizes_count = st.slider("Number of input sizes", min_value=3, max_value=8, value=5)
    if algorithm == "Bubble sort" and start_n * (2 ** (sizes_count - 1)) > 5000:
        st.warning("Bubble sort is capped at 5,000 elements. Choose a smaller starting size or fewer sizes.")

    if st.button("Run benchmark", type="primary"):
        with st.spinner("Running benchmarks..."):
            try:
                result = benchmark_algorithm(
                    algorithm=algorithm,
                    start_n=int(start_n),
                    count=int(sizes_count),
                    repeats=int(repeats)
                )
                st.session_state["benchmark_result"] = result
                st.session_state["benchmark_algorithm"] = algorithm
            except ValueError as exc:
                st.error(str(exc))
            except Exception as exc:
                st.error(f"Benchmark failed: {exc}")

    if "benchmark_result" in st.session_state:
        result = st.session_state["benchmark_result"]
        name = st.session_state.get("benchmark_algorithm", "Algorithm")
        fig = px.line(result, x="input_size", y="mean_time_ms", markers=True,
                      error_y="std_time_ms", title=f"{name}: measured execution time")
        fig.update_yaxes(title="Mean execution time (milliseconds)")
        st.plotly_chart(fig, use_container_width=True)
        st.dataframe(result, use_container_width=True)
        st.download_button("Download benchmark CSV", result.to_csv(index=False).encode("utf-8"),
                           file_name="benchmark_results.csv", mime="text/csv")
        st.caption("Measurements vary with CPU load, Python version, data distribution, and machine hardware.")

with tab3:
    st.subheader("Machine-learning runtime estimator")
    st.write("Run a few benchmark sizes first. A Random Forest regression model can then learn an empirical relationship between input size and measured runtime.")
    if "benchmark_result" not in st.session_state:
        st.warning("Run a benchmark in the Live Benchmarks tab to create training observations.")
    else:
        training = st.session_state["benchmark_result"].copy()
        if len(training) < 3:
            st.warning("At least three measured input sizes are required.")
        else:
            model, metrics = train_runtime_predictor(training)
            st.metric("Training R²", f"{metrics['r2']:.3f}" if metrics["r2"] is not None else "Unavailable")
            prediction_n = st.number_input("Input size to predict", min_value=1, max_value=1_000_000,
                                           value=int(training["input_size"].max() * 1.5), step=100)
            prediction = predict_runtime(model, int(prediction_n))
            st.metric("Estimated runtime", f"{prediction:.4f} ms")
            st.caption("This is an educational model trained on the current benchmark run. It is not a substitute for asymptotic analysis and extrapolation beyond observed sizes can be unreliable.")

with tab4:
    st.subheader("How to read Big-O")
    st.markdown("""
- **Big-O describes growth**, not exact execution time.
- **Time complexity** estimates how work grows as input size increases.
- **Space complexity** estimates additional memory usage.
- **Worst-case analysis** asks how expensive an algorithm can become for inputs of size *n*.
- Ignore constant factors and lower-order terms when describing asymptotic growth: `3n² + 5n + 9` is `O(n²)`.
    """)
    st.markdown("### Practical examples")
    st.code("""# O(1): constant-time access
first = values[0]

# O(n): scan every item
for value in values:
    if value == target:
        return value

# O(log n): binary search on sorted data
low, high = 0, len(values) - 1
while low <= high:
    mid = (low + high) // 2
    if values[mid] == target:
        return mid
    if values[mid] < target:
        low = mid + 1
    else:
        high = mid - 1

# O(n²): compare every pair
for i in range(len(values)):
    for j in range(len(values)):
        process(values[i], values[j])
""", language="python")
    st.markdown("### Important distinction")
    st.write("A benchmark tells you what happened on one machine for one workload. Complexity analysis explains how the algorithm is expected to scale as the input grows. Use both; never infer Big-O from one timing measurement.")

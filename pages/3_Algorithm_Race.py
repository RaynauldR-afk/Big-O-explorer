
"""Compare sorting algorithms under identical benchmark conditions."""

import plotly.express as px
import streamlit as st

from src.race import SORTING_ALGORITHMS, run_algorithm_race


st.title("Algorithm Race")
st.caption(
    "Compare sorting algorithms using identical datasets, "
    "repeated measurements and runtime visualizations."
)

st.info(
    "Each algorithm receives the same generated dataset for a given "
    "input size. Results are measured independently using Python's "
    "high-resolution performance timer."
)

# -----------------------------
# Benchmark configuration
# -----------------------------

st.subheader("Race configuration")

col1, col2 = st.columns(2)

with col1:
    selected_algorithms = st.multiselect(
        "Choose algorithms",
        options=list(SORTING_ALGORITHMS.keys()),
        default=list(SORTING_ALGORITHMS.keys()),
    )

    repeats = st.slider(
        "Repetitions per algorithm and input size",
        min_value=1,
        max_value=10,
        value=3,
    )

with col2:
    max_size = st.select_slider(
        "Maximum input size",
        options=[250, 500, 1000, 2000, 3000, 5000],
        value=2000,
    )

    seed = st.number_input(
        "Dataset seed",
        min_value=0,
        max_value=999999,
        value=42,
        step=1,
    )

sizes = [
    size
    for size in [100, 250, 500, 1000, 2000, 3000, 5000]
    if size <= max_size
]

st.write("**Input sizes:**", sizes)

if "race_results" not in st.session_state:
    st.session_state.race_results = None

# -----------------------------
# Run race
# -----------------------------

if st.button("Start Algorithm Race", type="primary"):
    if not selected_algorithms:
        st.warning("Select at least one algorithm.")
    else:
        try:
            with st.spinner("Running algorithm benchmarks..."):
                results = run_algorithm_race(
                    sizes=sizes,
                    repeats=repeats,
                    algorithms=selected_algorithms,
                    seed=int(seed),
                )

            st.session_state.race_results = results

            st.success("Algorithm race completed!")

        except (ValueError, RuntimeError) as error:
            st.error(str(error))

# -----------------------------
# Display results
# -----------------------------

results = st.session_state.race_results

if results is not None and not results.empty:
    st.divider()
    st.subheader("Performance comparison")

    fastest = (
        results.loc[results.groupby("input_size")["median_time_ms"].idxmin()]
        .sort_values("input_size")
    )

    metric1, metric2, metric3 = st.columns(3)

    metric1.metric(
        "Algorithms tested",
        results["algorithm"].nunique(),
    )

    metric2.metric(
        "Largest dataset",
        f"{results['input_size'].max():,}",
    )

    metric3.metric(
        "Total benchmark runs",
        int(results["repeats"].sum()),
    )

    # Runtime chart
    st.subheader("Runtime by input size")

    figure = px.line(
        results,
        x="input_size",
        y="median_time_ms",
        color="algorithm",
        markers=True,
        title="Median execution time",
        labels={
            "input_size": "Number of elements",
            "median_time_ms": "Median runtime (ms)",
            "algorithm": "Algorithm",
        },
    )

    figure.update_layout(
        template="plotly_dark",
        height=450,
    )

    st.plotly_chart(figure, use_container_width=True)

    # Winner table
    st.subheader("Fastest algorithm at each input size")

    st.dataframe(
        fastest[
            ["input_size", "algorithm", "median_time_ms"]
        ].rename(
            columns={
                "input_size": "Input size",
                "algorithm": "Fastest algorithm",
                "median_time_ms": "Median time (ms)",
            }
        ),
        use_container_width=True,
        hide_index=True,
    )

    # Full results
    st.subheader("Detailed benchmark results")

    st.dataframe(
        results.sort_values(["input_size", "median_time_ms"]),
        use_container_width=True,
        hide_index=True,
    )

    # Speedup calculation
    st.subheader("Speedup comparison")

    for size in sorted(results["input_size"].unique()):
        subset = results[results["input_size"] == size]
        ordered = subset.sort_values("median_time_ms")

        if len(ordered) > 1:
            fastest_row = ordered.iloc[0]
            slowest_row = ordered.iloc[-1]

            if fastest_row["median_time_ms"] > 0:
                speedup = (
                    slowest_row["median_time_ms"]
                    / fastest_row["median_time_ms"]
                )

                st.write(
                    f"At **{size:,} elements**, "
                    f"{fastest_row['algorithm']} was "
                    f"**{speedup:.2f}× faster** than "
                    f"{slowest_row['algorithm']} in this benchmark."
                )

    # CSV download
    csv_data = results.to_csv(index=False).encode("utf-8")

    st.download_button(
        "Download race results (CSV)",
        data=csv_data,
        file_name="algorithm_race_results.csv",
        mime="text/csv",
    )

    st.caption(
        "Benchmark timings are environment-dependent. Small datasets, "
        "Python interpreter overhead, machine load and other processes "
        "can affect results. These measurements illustrate practical "
        "runtime, not a formal proof of Big-O complexity."
    )
else:
    st.info("Configure your race and click Start Algorithm Race.")

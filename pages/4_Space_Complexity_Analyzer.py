
"""Interactive space complexity and memory usage analyzer."""

import plotly.express as px
import streamlit as st

from src.race import SORTING_ALGORITHMS
from src.memory_profiler import run_memory_analysis


st.title("Space Complexity Analyzer")

st.caption(
    "Investigate how algorithm memory consumption changes "
    "as input size increases."
)

st.info(
    "This analyzer uses Python's tracemalloc to estimate peak "
    "additional Python memory allocations during algorithm execution."
)

# ---------------------------------
# Configuration
# ---------------------------------

st.subheader("Analysis configuration")

col1, col2 = st.columns(2)

with col1:
    selected_algorithms = st.multiselect(
        "Select sorting algorithms",
        options=list(SORTING_ALGORITHMS.keys()),
        default=list(SORTING_ALGORITHMS.keys()),
    )

    repeats = st.slider(
        "Measurements per algorithm and input size",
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

# ---------------------------------
# Session state
# ---------------------------------

if "memory_results" not in st.session_state:
    st.session_state.memory_results = None

# ---------------------------------
# Run analysis
# ---------------------------------

if st.button("Run Memory Analysis", type="primary"):

    if not selected_algorithms:
        st.warning("Select at least one algorithm.")

    else:
        try:
            with st.spinner("Measuring memory consumption..."):

                results = run_memory_analysis(
                    sizes=sizes,
                    repeats=repeats,
                    algorithms=selected_algorithms,
                    seed=int(seed),
                )

            st.session_state.memory_results = results

            st.success("Memory analysis completed successfully!")

        except (ValueError, RuntimeError, TypeError) as error:
            st.error(str(error))

# ---------------------------------
# Display results
# ---------------------------------

results = st.session_state.memory_results

if results is not None and not results.empty:

    st.divider()

    st.subheader("Memory analysis overview")

    total_algorithms = results["algorithm"].nunique()

    largest_dataset = results["input_size"].max()

    highest_memory = results["median_peak_memory_kb"].max()

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Algorithms analyzed",
        total_algorithms,
    )

    col2.metric(
        "Largest dataset",
        f"{largest_dataset:,}",
    )

    col3.metric(
        "Highest peak memory",
        f"{highest_memory:,.2f} KB",
    )

    # ---------------------------------
    # Memory comparison chart
    # ---------------------------------

    st.subheader("Peak memory consumption")

    figure = px.line(
        results,
        x="input_size",
        y="median_peak_memory_kb",
        color="algorithm",
        markers=True,
        title="Input size versus peak memory usage",
        labels={
            "input_size": "Number of elements",
            "median_peak_memory_kb": "Peak memory (KB)",
            "algorithm": "Algorithm",
        },
    )

    figure.update_layout(
        template="plotly_dark",
        height=450,
    )

    st.plotly_chart(
        figure,
        use_container_width=True,
    )

    # ---------------------------------
    # Memory comparison table
    # ---------------------------------

    st.subheader("Detailed memory measurements")

    st.dataframe(
        results.sort_values(
            ["input_size", "median_peak_memory_bytes"]
        ).rename(
            columns={
                "algorithm": "Algorithm",
                "input_size": "Input size",
                "median_peak_memory_bytes": "Peak memory (bytes)",
                "median_peak_memory_kb": "Peak memory (KB)",
                "median_peak_memory_mb": "Peak memory (MB)",
                "repeats": "Measurements",
            }
        ),
        use_container_width=True,
        hide_index=True,
    )

    # ---------------------------------
    # Lowest memory usage
    # ---------------------------------

    st.subheader("Lowest memory usage by input size")

    winners = (
        results.loc[
            results.groupby("input_size")[
                "median_peak_memory_bytes"
            ].idxmin()
        ]
        .sort_values("input_size")
    )

    st.dataframe(
        winners[
            [
                "input_size",
                "algorithm",
                "median_peak_memory_kb",
            ]
        ].rename(
            columns={
                "input_size": "Input size",
                "algorithm": "Lowest memory algorithm",
                "median_peak_memory_kb": "Peak memory (KB)",
            }
        ),
        use_container_width=True,
        hide_index=True,
    )

    # ---------------------------------
    # CSV export
    # ---------------------------------

    csv_data = results.to_csv(index=False).encode("utf-8")

    st.download_button(
        "Download memory analysis (CSV)",
        data=csv_data,
        file_name="space_complexity_results.csv",
        mime="text/csv",
    )

    st.caption(
        "Important: tracemalloc measures Python memory allocations, "
        "not total operating-system process memory. Measurements "
        "are affected by Python implementation, object allocation "
        "patterns and runtime environment. Empirical measurements "
        "illustrate memory behavior but do not formally prove "
        "asymptotic space complexity."
    )

else:

    st.info(
        "Configure your analysis and click Run Memory Analysis."
    )

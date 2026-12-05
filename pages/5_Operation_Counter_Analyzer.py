"""Operation Counter Analyzer dashboard."""

import streamlit as st
import plotly.express as px

from src.operation_counter import (
    ALGORITHMS,
    INPUT_PATTERNS,
    analyze_operations,
)


st.set_page_config(
    page_title="Operation Counter Analyzer",
    page_icon="🔬",
    layout="wide",
)

st.title("🔬 Operation Counter Analyzer")

st.write(
    """
    Investigate how sorting algorithms behave internally.

    Measure comparisons, swaps, writes and passes instead of relying
    only on execution time.
    """
)

st.sidebar.header("Experiment Settings")

selected_algorithms = st.sidebar.multiselect(
    "Select sorting algorithms",
    options=ALGORITHMS,
    default=ALGORITHMS,
)

pattern = st.sidebar.selectbox(
    "Input data pattern",
    options=INPUT_PATTERNS,
)

start_size = st.sidebar.number_input(
    "Starting input size",
    min_value=10,
    max_value=1000,
    value=50,
    step=10,
)

number_of_sizes = st.sidebar.slider(
    "Number of input sizes",
    min_value=3,
    max_value=7,
    value=5,
)

repeats = st.sidebar.slider(
    "Repetitions per input size",
    min_value=1,
    max_value=5,
    value=3,
)

input_sizes = [
    int(start_size) * (2 ** i)
    for i in range(number_of_sizes)
]

st.subheader("Experiment Overview")

col1, col2, col3 = st.columns(3)

col1.metric("Algorithms selected", len(selected_algorithms))
col2.metric("Input sizes", len(input_sizes))
col3.metric("Largest input", f"{max(input_sizes):,}")

st.write("Input sizes:", ", ".join(f"{n:,}" for n in input_sizes))

if max(input_sizes) > 5000:
    st.warning(
        "Large input sizes can take a long time with quadratic algorithms. "
        "Reduce the starting size or number of input sizes."
    )

if st.button("▶ Run operation analysis", type="primary"):

    if not selected_algorithms:
        st.error("Select at least one sorting algorithm.")

    elif max(input_sizes) > 5000:
        st.error("The maximum supported input size is 5,000.")

    else:
        try:
            with st.spinner("Counting algorithm operations..."):
                results = analyze_operations(
                    input_sizes=input_sizes,
                    algorithms=selected_algorithms,
                    pattern=pattern,
                    repeats=repeats,
                )

            st.session_state["operation_results"] = results
            st.success("Operation analysis completed!")

        except (ValueError, RuntimeError) as exc:
            st.error(str(exc))

if "operation_results" in st.session_state:

    results = st.session_state["operation_results"].copy()

    st.divider()
    st.subheader("Operation Count Visualization")

    metric_options = {
        "Total operations": "mean_total_operations",
        "Comparisons": "mean_comparisons",
        "Swaps": "mean_swaps",
        "Writes": "mean_writes",
        "Passes": "mean_passes",
    }

    selected_metric = st.selectbox(
        "Choose operation metric",
        options=list(metric_options.keys()),
    )

    metric_column = metric_options[selected_metric]

    fig = px.line(
        results,
        x="input_size",
        y=metric_column,
        color="algorithm",
        markers=True,
        title=f"{selected_metric} versus input size",
        template="plotly_dark",
    )

    fig.update_layout(
        xaxis_title="Input size (n)",
        yaxis_title=f"Average {selected_metric.lower()}",
        paper_bgcolor="#0b1020",
        plot_bgcolor="#111827",
        font=dict(color="#e2e8f0"),
    )

    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Operation Count Results")

    st.dataframe(
        results,
        use_container_width=True,
        hide_index=True,
    )

    csv = results.to_csv(index=False).encode("utf-8")

    st.download_button(
        "⬇ Download operation analysis CSV",
        data=csv,
        file_name="operation_counter_results.csv",
        mime="text/csv",
    )

    st.divider()
    st.subheader("Understanding the measurements")

    st.markdown(
        """
        - **Comparisons:** Checks that compare two data values.
        - **Swaps:** Exchanges between two positions.
        - **Writes:** Assignments or output writes performed by the algorithm.
        - **Passes:** Outer iterations or merge-width sweeps.
        - **Total operations:** Comparisons plus writes.

        These counters measure selected algorithm operations, not CPU
        instructions or elapsed execution time.
        """
    )

    st.info(
        "Try running the same algorithms with random, already sorted "
        "and reverse sorted data. Their operation counts can change "
        "depending on the input pattern."
    )
else:
    st.info("Configure your experiment and click Run operation analysis.")
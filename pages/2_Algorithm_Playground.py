
"""Interactive sorting and searching playground."""

import random
import time

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from src.playground_algorithms import sorting_steps, search_steps


# -----------------------------
# Page introduction
# -----------------------------

st.title("Algorithm Playground")
st.caption(
    "Explore sorting and searching algorithms through "
    "visual execution and performance counters."
)

if "playground_input" not in st.session_state:
    st.session_state.playground_input = "42, 15, 8, 23, 4, 16, 9, 31, 12"


# -----------------------------
# Dataset controls
# -----------------------------

st.subheader("Your dataset")

if st.button("Generate random sample"):
    sample = [random.randint(1, 100) for _ in range(12)]
    st.session_state.playground_input = ", ".join(map(str, sample))

values_text = st.text_input(
    "Enter numbers separated by commas",
    key="playground_input",
    help="Example: 42, 15, 8, 23, 4, 16",
)

try:
    values = [
        int(item.strip())
        for item in values_text.split(",")
        if item.strip()
    ]

    if not values:
        raise ValueError("Enter at least one number.")

    if len(values) > 40:
        raise ValueError("Use no more than 40 numbers for animation.")

except ValueError as error:
    st.error(f"Invalid dataset: {error}")
    st.stop()

st.write(f"**Dataset size:** {len(values)} elements")


# -----------------------------
# Visualization helper
# -----------------------------

def draw_array(data, active_indexes=(), title="Array"):
    colors = [
        "#F59E0B" if index in active_indexes else "#6366F1"
        for index in range(len(data))
    ]

    figure = go.Figure(
        data=[
            go.Bar(
                x=list(range(len(data))),
                y=data,
                marker_color=colors,
                text=data,
                textposition="outside",
            )
        ]
    )

    figure.update_layout(
        title=title,
        xaxis_title="Array index",
        yaxis_title="Value",
        height=380,
        template="plotly_dark",
        showlegend=False,
        margin=dict(l=20, r=20, t=55, b=20),
    )

    return figure


# -----------------------------
# Sorting playground
# -----------------------------

sorting_tab, searching_tab = st.tabs(
    ["Sorting Algorithms", "Searching Algorithms"]
)

with sorting_tab:
    st.subheader("Watch sorting algorithms in action")

    algorithm = st.selectbox(
        "Choose a sorting algorithm",
        ["Bubble Sort", "Selection Sort", "Insertion Sort"],
    )

    speed = st.slider(
        "Animation delay (seconds)",
        min_value=0.0,
        max_value=0.30,
        value=0.05,
        step=0.01,
    )

    st.caption(
        "Orange bars represent elements currently being compared "
        "or moved."
    )

    start_sort = st.button(
        "Start sorting",
        type="primary",
        key="start_sort",
    )

    chart_placeholder = st.empty()

    metric1, metric2, metric3 = st.columns(3)
    comparison_metric = metric1.empty()
    move_metric = metric2.empty()
    status_metric = metric3.empty()

    if start_sort:
        comparison_metric.metric("Comparisons", 0)
        move_metric.metric("Swaps / moves", 0)
        status_metric.metric("Status", "Running")

        progress = st.progress(0)
        steps = list(sorting_steps(values, algorithm))

        total_frames = max(1, len(steps))
        for frame, (current, active, comparisons, moves) in enumerate(steps):
            chart_placeholder.plotly_chart(
                draw_array(current, active, algorithm),
                use_container_width=True,
            )

            comparison_metric.metric("Comparisons", comparisons)
            move_metric.metric("Swaps / moves", moves)

            progress.progress(
                min(1.0, (frame + 1) / total_frames)
            )

            if speed > 0:
                time.sleep(speed)

        status_metric.metric("Status", "Completed")

        st.success("Sorting completed successfully!")

        st.write("**Final sorted array:**")
        st.code(str(sorted(values)))


# -----------------------------
# Searching playground
# -----------------------------

with searching_tab:
    st.subheader("Watch searching algorithms in action")

    search_algorithm = st.selectbox(
        "Choose a searching algorithm",
        ["Linear Search", "Binary Search"],
    )

    target = st.number_input(
        "Number to search for",
        value=int(values[0]),
        step=1,
    )

    search_speed = st.slider(
        "Search animation delay (seconds)",
        min_value=0.0,
        max_value=0.50,
        value=0.15,
        step=0.01,
    )

    if search_algorithm == "Binary Search":
        search_data = sorted(values)
        st.info(
            "Binary Search requires sorted data. "
            "The playground sorts your dataset before searching."
        )
    else:
        search_data = values.copy()

    st.write("**Search dataset:**", search_data)

    start_search = st.button(
        "Start searching",
        type="primary",
        key="start_search",
    )

    search_chart = st.empty()

    search_metric1, search_metric2 = st.columns(2)
    search_comparisons = search_metric1.empty()
    search_status = search_metric2.empty()

    if start_search:
        search_comparisons.metric("Comparisons", 0)
        search_status.metric("Status", "Searching")

        result = None

        for active, comparisons, found_index in search_steps(
            search_data,
            int(target),
            search_algorithm,
        ):
            search_chart.plotly_chart(
                draw_array(
                    search_data,
                    active,
                    search_algorithm,
                ),
                use_container_width=True,
            )

            search_comparisons.metric(
                "Comparisons",
                comparisons,
            )

            if found_index is not None:
                result = found_index
                break

            if search_speed > 0:
                time.sleep(search_speed)

        if result is not None and result >= 0:
            search_status.metric("Status", "Found")
            st.success(
                f"Target {target} found at index {result}."
            )
        else:
            search_status.metric("Status", "Not found")
            st.warning(f"Target {target} was not found.")

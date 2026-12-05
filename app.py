
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go


from src.complexity import (
    COMPLEXITIES,
    DESCRIPTIONS,
    EXAMPLES,
    theoretical_operations,
)

from src.benchmark import benchmark_algorithm
from src.ml.predictor import (
    train_runtime_predictor,
    predict_runtime,
)

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Big-O Explorer",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --------------------------------------------------
# CUSTOM DARK THEME
# --------------------------------------------------

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }

    .stApp {
        background: #0b1020;
        color: #f1f5f9;
    }

    [data-testid="stSidebar"] {
        background: #111827;
        border-right: 1px solid #263247;
    }

    [data-testid="stHeader"] {
        background: transparent;
    }

    .hero {
        background: linear-gradient(120deg, #18233d, #241c46);
        padding: 30px;
        border-radius: 18px;
        border: 1px solid #394466;
        margin-bottom: 25px;
    }

    .hero h1 {
        color: #ffffff;
        font-size: 36px;
        font-weight: 800;
        margin-bottom: 8px;
    }

    .hero p {
        color: #b9c6dc;
        font-size: 15px;
    }

    .metric-card {
        background: #151e32;
        border: 1px solid #2b3851;
        padding: 19px;
        border-radius: 14px;
        min-height: 112px;
    }

    .metric-label {
        color: #9caec8;
        font-size: 13px;
        margin-bottom: 9px;
    }

    .metric-value {
        color: #ffffff;
        font-size: 26px;
        font-weight: 800;
    }

    .metric-caption {
        color: #94a3b8;
        font-size: 12px;
        margin-top: 5px;
    }

    .section-heading {
        color: #f8fafc;
        font-size: 22px;
        font-weight: 700;
        margin-top: 18px;
        margin-bottom: 12px;
    }

    .info-card {
        background: #151e32;
        border: 1px solid #2b3851;
        padding: 18px;
        border-radius: 14px;
        margin-bottom: 12px;
    }

    .complexity-label {
        color: #a78bfa;
        font-size: 23px;
        font-weight: 800;
    }

    .small-muted {
        color: #94a3b8;
        font-size: 13px;
    }

    div.stButton > button {
        border-radius: 9px;
        font-weight: 600;
    }

    div[data-testid="stMetric"] {
        background: #151e32;
        border: 1px solid #2b3851;
        padding: 14px;
        border-radius: 12px;
    }

    .stTabs [data-baseweb="tab"] {
        color: #cbd5e1;
    }

    .stTabs [aria-selected="true"] {
        color: #a78bfa !important;
    }

    hr {
        border-color: #263247;
    }
</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# HELPER FUNCTIONS
# --------------------------------------------------

def format_number(value):
    """Format very large values without displaying unwieldy integers."""

    if value >= 1e12:
        return f"{value:.2e}"
    if value >= 1e9:
        return f"{value / 1e9:.2f}B"
    if value >= 1e6:
        return f"{value / 1e6:.2f}M"
    if value >= 1e3:
        return f"{value / 1e3:.2f}K"

    return f"{value:,.2f}"


def make_metric(label, value, caption):
    st.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-label">{label}</div>
            <div class="metric-value">{value}</div>
            <div class="metric-caption">{caption}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def build_growth_chart(selected_classes, max_n):
    """Create theoretical growth curves for selected classes."""

    sizes = sorted(set([
        1, 2, 5, 10,
        max(1, max_n // 100),
        max(1, max_n // 20),
        max(1, max_n // 10),
        max(1, max_n // 5),
        max(1, max_n // 2),
        max_n,
    ]))

    fig = go.Figure()

    for complexity in selected_classes:
        operations = [
            theoretical_operations(complexity, n)
            for n in sizes
        ]

        fig.add_trace(
            go.Scatter(
                x=sizes,
                y=operations,
                mode="lines+markers",
                name=complexity,
                line=dict(width=3),
                marker=dict(size=7),
                hovertemplate=(
                    "Input size: %{x:,}<br>"
                    "Estimated operations: %{y:.3e}"
                    "<extra>%{fullData.name}</extra>"
                ),
            )
        )

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="#0b1020",
        plot_bgcolor="#111827",
        font=dict(color="#e2e8f0"),
        height=480,
        margin=dict(l=15, r=15, t=35, b=15),
        xaxis_title="Input size (n)",
        yaxis_title="Estimated operations",
        yaxis_type="log",
        hovermode="x unified",
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="left",
            x=0,
        ),
    )

    return fig


# --------------------------------------------------
# HEADER
# --------------------------------------------------

st.markdown("""
<div class="hero">
    <h1>📈 Big-O Explorer</h1>
    <p>
        Algorithm Complexity Analysis & Performance Intelligence.
        Explore algorithm growth, compare computational costs,
        and understand how your algorithms scale.
    </p>
</div>
""", unsafe_allow_html=True)


# --------------------------------------------------
# SIDEBAR NAVIGATION
# --------------------------------------------------

st.sidebar.title("⚡ BIG-O EXPLORER")
st.sidebar.caption("Algorithm Intelligence Platform")

page = st.sidebar.radio(
    "NAVIGATION",
    [
        "Complexity Dashboard",
        "Live Benchmarks",
        "ML Runtime Predictor",
        "Learning Center",
    ],
)

st.sidebar.divider()
st.sidebar.caption("COMPUTATIONAL ANALYSIS")
st.sidebar.markdown("Python · Pandas · Plotly · Scikit-learn")


# --------------------------------------------------
# PAGE 1: COMPLEXITY DASHBOARD
# --------------------------------------------------

if page == "Complexity Dashboard":

    st.markdown(
        '<div class="section-heading">Complexity Control Center</div>',
        unsafe_allow_html=True,
    )

    col1, col2 = st.columns([1, 1])

    with col1:
        selected_classes = st.multiselect(
            "Select complexity classes",
            options=list(COMPLEXITIES.keys()),
            default=[
                "O(1)",
                "O(log n)",
                "O(n)",
                "O(n log n)",
                "O(n²)",
                "O(2ⁿ)",
            ],
        )

    with col2:
        max_n = st.slider(
            "Maximum input size",
            min_value=10,
            max_value=10000,
            value=1000,
            step=10,
        )

    st.divider()

    if not selected_classes:
        st.warning("Select at least one complexity class.")
        st.stop()

    selected_class = st.selectbox(
        "Inspect an individual complexity class",
        options=selected_classes,
    )

    operations = theoretical_operations(selected_class, max_n)

    # KPI cards
    c1, c2, c3 = st.columns(3)

    with c1:
        make_metric(
            "INPUT SIZE",
            f"{max_n:,}",
            "Number of input elements",
        )

    with c2:
        make_metric(
            "SELECTED COMPLEXITY",
            selected_class,
            COMPLEXITIES[selected_class],
        )

    with c3:
        make_metric(
            "ESTIMATED OPERATIONS",
            format_number(operations),
            "Theoretical growth estimate",
        )

    st.markdown(
        '<div class="section-heading">Algorithm Growth Visualization</div>',
        unsafe_allow_html=True,
    )

    st.caption(
        "Move the input-size slider or change the selected classes "
        "to update the graph."
    )

    fig = build_growth_chart(selected_classes, max_n)
    st.plotly_chart(fig, use_container_width=True)

    # Selected complexity explanation
    st.markdown(
        '<div class="section-heading">Complexity Breakdown</div>',
        unsafe_allow_html=True,
    )

    left, right = st.columns([1, 1])

    with left:
        st.markdown(
            f"""
            <div class="info-card">
                <div class="complexity-label">{selected_class}</div>
                <h4>{COMPLEXITIES[selected_class]} Time Complexity</h4>
                <p class="small-muted">
                    {DESCRIPTIONS[selected_class]}
                </p>
                <hr>
                <p><b>Typical examples</b></p>
                <p class="small-muted">{EXAMPLES[selected_class]}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with right:
        st.markdown(
            '<div class="info-card">',
            unsafe_allow_html=True,
        )

        st.markdown("#### Estimated operations")

        st.metric(
            "For the selected input size",
            format_number(operations),
        )

        st.metric(
            "Input size",
            f"{max_n:,}",
        )

        st.markdown(
            '<p class="small-muted">'
            'These are representative mathematical growth estimates, '
            'not measured execution times.'
            '</p></div>',
            unsafe_allow_html=True,
        )

    # Comparison table
    st.markdown(
        '<div class="section-heading">Complexity Comparison Table</div>',
        unsafe_allow_html=True,
    )

    comparison_sizes = [
        10,
        100,
        1000,
        10000,
    ]

    comparison_rows = []

    for complexity in selected_classes:
        row = {"Complexity": complexity}

        for n in comparison_sizes:
            row[f"n = {n:,}"] = format_number(
                theoretical_operations(complexity, n)
            )

        comparison_rows.append(row)

    comparison_df = pd.DataFrame(comparison_rows)

    st.dataframe(
        comparison_df,
        use_container_width=True,
        hide_index=True,
    )

    csv = comparison_df.to_csv(index=False).encode("utf-8")

    st.download_button(
        "⬇ Download complexity comparison",
        data=csv,
        file_name="big_o_complexity_comparison.csv",
        mime="text/csv",
    )

    st.info(
        "Engineering note: Big-O describes asymptotic growth. "
        "Actual performance also depends on implementation, hardware, "
        "input distribution and constant factors."
    )


# --------------------------------------------------
# PAGE 2: LIVE BENCHMARKS
# --------------------------------------------------

elif page == "Live Benchmarks":

    st.markdown(
        '<div class="section-heading">Algorithm Performance Laboratory</div>',
        unsafe_allow_html=True,
    )

    st.write(
        "Run actual Python algorithms and measure their execution times."
    )

    algorithm = st.selectbox(
        "Choose algorithm",
        [
            "Linear search",
            "Binary search",
            "Hash lookup",
            "Merge sort",
            "Bubble sort",
        ],
    )

    c1, c2, c3 = st.columns(3)

    with c1:
        start_n = st.number_input(
            "Starting input size",
            min_value=100,
            max_value=20000,
            value=500,
            step=100,
        )

    with c2:
        repeats = st.number_input(
            "Benchmark repetitions",
            min_value=1,
            max_value=7,
            value=3,
        )

    with c3:
        sizes_count = st.slider(
            "Number of input sizes",
            min_value=3,
            max_value=8,
            value=5,
        )

    if st.button("▶ Run benchmark", type="primary"):

        if (
            algorithm == "Bubble sort"
            and start_n * (2 ** (sizes_count - 1)) > 5000
        ):
            st.error(
                "Bubble sort is capped at 5,000 elements. "
                "Reduce the starting size or number of input sizes."
            )

        else:
            with st.spinner("Running algorithm benchmarks..."):

                try:
                    result = benchmark_algorithm(
                        algorithm=algorithm,
                        start_n=int(start_n),
                        count=int(sizes_count),
                        repeats=int(repeats),
                    )

                    st.session_state["benchmark_result"] = result
                    st.session_state["benchmark_algorithm"] = algorithm

                    st.success("Benchmark completed successfully!")

                except Exception as exc:
                    st.error(f"Benchmark failed: {exc}")

    if "benchmark_result" in st.session_state:

        result = st.session_state["benchmark_result"]

        st.markdown("### Benchmark Results")

        fig = px.line(
            result,
            x="input_size",
            y="mean_time_ms",
            markers=True,
            error_y="std_time_ms",
            template="plotly_dark",
            title="Measured execution time",
        )

        fig.update_layout(
            paper_bgcolor="#0b1020",
            plot_bgcolor="#111827",
            font=dict(color="#e2e8f0"),
            xaxis_title="Input size",
            yaxis_title="Mean execution time (ms)",
        )

        st.plotly_chart(fig, use_container_width=True)

        st.dataframe(
            result,
            use_container_width=True,
            hide_index=True,
        )

        st.download_button(
            "⬇ Download benchmark results",
            result.to_csv(index=False).encode("utf-8"),
            file_name="benchmark_results.csv",
            mime="text/csv",
        )


# --------------------------------------------------
# PAGE 3: ML RUNTIME PREDICTOR
# --------------------------------------------------

elif page == "ML Runtime Predictor":

    st.markdown(
        '<div class="section-heading">Machine Learning Runtime Predictor</div>',
        unsafe_allow_html=True,
    )

    st.write(
        "Train a Random Forest regression model using measured "
        "algorithm benchmark results."
    )

    if "benchmark_result" not in st.session_state:

        st.warning(
            "Run a benchmark first in the Live Benchmarks section."
        )

    else:

        training = st.session_state["benchmark_result"].copy()

        if len(training) < 3:

            st.warning(
                "At least three benchmark observations are required."
            )

        else:

            model, metrics = train_runtime_predictor(training)

            if metrics["r2"] is not None:
                st.metric(
                    "Model evaluation R²",
                    f"{metrics['r2']:.3f}",
                )
            else:
                st.info(
                    "More benchmark observations are needed for "
                    "a meaningful held-out evaluation."
                )

            prediction_n = st.number_input(
                "Input size to predict",
                min_value=1,
                max_value=1000000,
                value=int(training["input_size"].max() * 1.5),
                step=100,
            )

            if st.button("Predict runtime", type="primary"):

                prediction = predict_runtime(
                    model,
                    int(prediction_n),
                )

                st.success(
                    f"Estimated execution time: {prediction:.4f} ms"
                )

                st.caption(
                    "This is an educational prediction based on the "
                    "current benchmark data. Extrapolation can be unreliable."
                )


# --------------------------------------------------
# PAGE 4: LEARNING CENTER
# --------------------------------------------------

elif page == "Learning Center":

    st.markdown(
        '<div class="section-heading">Computer Science Learning Center</div>',
        unsafe_allow_html=True,
    )

    st.write(
        "Explore the mathematical foundations of algorithm complexity."
    )

    for complexity, name in COMPLEXITIES.items():

        with st.expander(f"{complexity} — {name}"):

            st.write(DESCRIPTIONS[complexity])

            st.markdown(
                f"**Examples:** {EXAMPLES[complexity]}"
            )

            st.code(
                f"# Representative growth model\n"
                f"# {complexity}",
                language="python",
            )

    st.divider()

    st.markdown("### Important engineering concepts")

    st.markdown("""
    **Time complexity:** How the number of computational operations
    grows as input size increases.

    **Space complexity:** How additional memory consumption grows
    as input size increases.

    **Best case:** The most favorable input conditions.

    **Average case:** Expected behavior across a specified input
    distribution.

    **Worst case:** The maximum computational work for inputs of
    a given size.

    **Asymptotic analysis:** The study of algorithm behavior as
    input size becomes very large.
    """)

    st.success(
        "Remember: an algorithm with a better Big-O classification "
        "is not necessarily faster for every small input size."
    )


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.markdown(
    """
    <div style="text-align:center; color:#718096; padding:15px;">
        BIG-O EXPLORER · ALGORITHM INTELLIGENCE PLATFORM<br>
        Built with Python, Streamlit, Plotly and Scikit-learn
    </div>
    """,
    unsafe_allow_html=True,
)


import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import io

from calculators import (
    CONFIDENCE_LEVELS,
    mean_ci,
    variance_ci,
    proportion_ci_wilson,
    mean_ht_two_tailed,
    variance_ht_two_tailed,
    proportion_ht_two_tailed
)

from graphs import (
    plot_mean_ci,
    plot_variance_ci,
    plot_proportion_ci,
    plot_mean_ht,
    plot_variance_ht,
    plot_proportion_ht
)

# ==================================================
# PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="Advanced Statistics Analyzer",
    page_icon="📊",
    layout="wide"
)

st.markdown("""
<style>
.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
}
h1, h2, h3 {
    color: #17365D;
}
div[data-testid="stMetric"] {
    background: #f4f7fb;
    padding: 12px;
    border-radius: 10px;
}
</style>
""", unsafe_allow_html=True)


# ==================================================
# SESSION STATE
# ==================================================

if "ci_history" not in st.session_state:
    st.session_state.ci_history = []

if "ht_history" not in st.session_state:
    st.session_state.ht_history = []


# ==================================================
# SIDEBAR
# ==================================================

st.sidebar.title("📊 Statistics Analyzer")

page = st.sidebar.radio(
    "Navigate",
    [
        "🏠 Home",
        "⚖️ Confidence Intervals",
        "🧪 Hypothesis Testing",
        "📋 Results & Tables"
    ]
)

st.sidebar.caption(
    "All calculations use values entered by you. "
    "No preset dataset is used."
)


# ==================================================
# HELPER FUNCTIONS
# ==================================================

def show_result(res, keys):

    cols = st.columns(len(keys))

    for col, (label, key) in zip(cols, keys):
        col.metric(label, f"{res[key]:.5g}")

    with st.expander("Calculation details"):
        st.write("**Formula:**", res["formula"])
        st.json(res)


def show_download(fig, filename):

    st.pyplot(fig, use_container_width=True)

    buf = io.BytesIO()

    fig.savefig(
        buf,
        format="png",
        dpi=180,
        bbox_inches="tight"
    )

    buf.seek(0)

    st.download_button(
        "⬇️ Download graph (PNG)",
        data=buf.getvalue(),
        file_name=filename,
        mime="image/png"
    )

    plt.close(fig)


# ==================================================
# HOME PAGE
# ==================================================

if page == "🏠 Home":

    st.title(
        "📊 Advanced Statistics and Probability Analyzer"
    )

    st.write(
        "An interactive application for confidence "
        "intervals and two-tailed hypothesis tests."
    )

    a, b = st.columns(2)

    with a:

        st.subheader("Part 1 — Confidence Intervals")

        st.markdown("""
        - Mean (μ): one-sample t interval
        - Variance (σ²): chi-square interval
        - Proportion (p): Wilson score interval
        """)

    with b:

        st.subheader("Part 2 — Hypothesis Testing")

        st.markdown("""
        - Mean (μ): one-sample t-test
        - Variance (σ²): chi-square test
        - Proportion (p): one-proportion z-test
        """)

    st.info(
        "Choose a section from the sidebar, enter your "
        "own values, then press Calculate."
    )

    st.warning(
        "The variance confidence interval and variance "
        "test assume a normally distributed population."
    )


# ==================================================
# CONFIDENCE INTERVALS
# ==================================================

elif page == "⚖️ Confidence Intervals":

    st.title("Part 1: Confidence Intervals")

    kind = st.radio(
        "Select parameter",
        ["Mean (μ)", "Variance (σ²)", "Proportion (p)"],
        horizontal=True
    )

    cl = st.selectbox(
        "Confidence level",
        CONFIDENCE_LEVELS,
        index=1,
        format_func=lambda v: f"{v:.0%}"
    )

    # INPUT FORM ONLY
    with st.form("ci_form"):

        n = st.number_input(
            "Sample size (n)",
            min_value=2,
            value=30,
            step=1
        )

        if kind == "Mean (μ)":

            xbar = st.number_input(
                "Sample mean (x̄)",
                value=0.0
            )

            s = st.number_input(
                "Sample standard deviation (s)",
                min_value=0.0,
                value=1.0
            )

        elif kind == "Variance (σ²)":

            s2 = st.number_input(
                "Sample variance (s²)",
                min_value=0.0,
                value=1.0
            )

        else:

            x = st.number_input(
                "Number of successes (x)",
                min_value=0,
                max_value=int(n),
                value=0,
                step=1
            )

        submitted = st.form_submit_button(
            "Calculate Confidence Interval"
        )

    # RESULTS OUTSIDE THE FORM
    if submitted:

        try:

            if kind == "Mean (μ)":

                res = mean_ci(
                    int(n), xbar, s, cl
                )

                st.session_state.ci_history.append(res)

                st.success("Mean confidence interval calculated.")

                show_result(
                    res,
                    [
                        ("Lower bound", "lower_bound"),
                        ("Upper bound", "upper_bound"),
                        ("Margin of error", "margin_of_error")
                    ]
                )

                fig = plot_mean_ci(
                    n,
                    xbar,
                    res["lower_bound"],
                    res["upper_bound"],
                    cl
                )

                show_download(
                    fig,
                    "mean_confidence_interval.png"
                )

            elif kind == "Variance (σ²)":

                res = variance_ci(
                    int(n), s2, cl
                )

                st.session_state.ci_history.append(res)

                st.success("Variance confidence interval calculated.")

                st.info(
                    "Assumption: the sampled population is "
                    "normally distributed."
                )

                show_result(
                    res,
                    [
                        ("Lower bound", "lower_bound"),
                        ("Upper bound", "upper_bound")
                    ]
                )

                fig = plot_variance_ci(
                    n,
                    s2,
                    res["lower_bound"],
                    res["upper_bound"],
                    cl
                )

                show_download(
                    fig,
                    "variance_confidence_interval.png"
                )

            else:

                res = proportion_ci_wilson(
                    int(n), int(x), cl
                )

                st.session_state.ci_history.append(res)

                st.success("Proportion confidence interval calculated.")

                show_result(
                    res,
                    [
                        ("Sample proportion", "p_hat"),
                        ("Lower bound", "lower_bound"),
                        ("Upper bound", "upper_bound")
                    ]
                )

                fig = plot_proportion_ci(
                    n,
                    res["p_hat"],
                    res["lower_bound"],
                    res["upper_bound"],
                    cl
                )

                show_download(
                    fig,
                    "proportion_confidence_interval.png"
                )

        except Exception as e:

            st.error(f"Calculation error: {e}")


# ==================================================
# HYPOTHESIS TESTING
# ==================================================

elif page == "🧪 Hypothesis Testing":

    st.title("Part 2: Hypothesis Testing")

    kind = st.radio(
        "Select parameter",
        ["Mean (μ)", "Variance (σ²)", "Proportion (p)"],
        horizontal=True
    )

    alpha = st.selectbox(
        "Significance level (α)",
        [0.10, 0.05, 0.01],
        index=1,
        format_func=lambda v: f"{v:g}"
    )

    # INPUT FORM ONLY
    with st.form("ht_form"):

        n = st.number_input(
            "Sample size (n)",
            min_value=2,
            value=30,
            step=1
        )

        if kind == "Mean (μ)":

            xbar = st.number_input(
                "Sample mean (x̄)",
                value=0.0
            )

            s = st.number_input(
                "Sample standard deviation (s)",
                min_value=0.0,
                value=1.0
            )

            mu0 = st.number_input(
                "Hypothesized mean (μ₀)",
                value=0.0
            )

        elif kind == "Variance (σ²)":

            s2 = st.number_input(
                "Sample variance (s²)",
                min_value=0.0,
                value=1.0
            )

            sigma02 = st.number_input(
                "Hypothesized variance (σ₀²)",
                min_value=0.0,
                value=1.0
            )

        else:

            x = st.number_input(
                "Number of successes (x)",
                min_value=0,
                max_value=int(n),
                value=0,
                step=1
            )

            p0 = st.number_input(
                "Hypothesized proportion (p₀)",
                min_value=0.0001,
                max_value=0.9999,
                value=0.5,
                step=0.01
            )

        submitted = st.form_submit_button(
            "Run Hypothesis Test"
        )

    # RESULTS OUTSIDE THE FORM
    if submitted:

        try:

            if kind == "Mean (μ)":

                res = mean_ht_two_tailed(
                    int(n), xbar, s, mu0, alpha
                )

                st.session_state.ht_history.append(res)

                st.success("Mean hypothesis test completed.")

                st.metric("Decision", res["decision"])

                show_result(
                    res,
                    [
                        ("t statistic", "t_statistic"),
                        ("p-value", "p_value")
                    ]
                )

                fig = plot_mean_ht(
                    res["t_statistic"],
                    res["p_value"],
                    alpha,
                    n
                )

                show_download(
                    fig,
                    "mean_t_test.png"
                )

                st.write(
                    f"H₀: μ = {mu0}; H₁: μ ≠ {mu0}."
                )

            elif kind == "Variance (σ²)":

                res = variance_ht_two_tailed(
                    int(n), s2, sigma02, alpha
                )

                st.session_state.ht_history.append(res)

                st.success("Variance hypothesis test completed.")

                st.warning(
                    "Assumption: the sampled population is "
                    "normally distributed."
                )

                st.metric("Decision", res["decision"])

                show_result(
                    res,
                    [
                        ("Chi-square statistic", "chi2_statistic"),
                        ("p-value", "p_value")
                    ]
                )

                fig = plot_variance_ht(
                    res["chi2_statistic"],
                    res["p_value"],
                    alpha,
                    n
                )

                show_download(
                    fig,
                    "variance_chi_square_test.png"
                )

                st.write(
                    f"H₀: σ² = {sigma02}; H₁: σ² ≠ {sigma02}."
                )

            else:

                res = proportion_ht_two_tailed(
                    int(n), int(x), p0, alpha
                )

                st.session_state.ht_history.append(res)

                st.success("Proportion hypothesis test completed.")

                if not res["assumptions_ok"]:

                    st.warning(
                        "Normal approximation condition is not "
                        "satisfied (n·p₀ and n·(1−p₀) should both "
                        "be at least 5). Interpret the Z-test cautiously."
                    )

                st.metric("Decision", res["decision"])

                show_result(
                    res,
                    [
                        ("Z statistic", "z_statistic"),
                        ("p-value", "p_value"),
                        ("Sample proportion", "p_hat")
                    ]
                )

                fig = plot_proportion_ht(
                    res["z_statistic"],
                    res["p_value"],
                    alpha
                )

                show_download(
                    fig,
                    "proportion_z_test.png"
                )

                st.write(
                    f"H₀: p = {p0}; H₁: p ≠ {p0}."
                )

        except Exception as e:

            st.error(f"Calculation error: {e}")


# ==================================================
# RESULTS & TABLES
# ==================================================

elif page == "📋 Results & Tables":

    st.title("Results & Tables")

    # CONFIDENCE INTERVAL HISTORY
    st.subheader("Confidence Interval History")

    if st.session_state.ci_history:

        ci_df = pd.DataFrame([
            {
                "Parameter": r["parameter"],
                "n": r["n"],
                "Estimate": r.get(
                    "xbar",
                    r.get("s2", r.get("p_hat"))
                ),
                "Lower bound": r["lower_bound"],
                "Upper bound": r["upper_bound"],
                "Confidence level": (
                    f'{r["confidence_level"]:.0%}'
                )
            }
            for r in st.session_state.ci_history
        ])

        st.dataframe(
            ci_df,
            use_container_width=True
        )

        st.download_button(
            "⬇️ Download CI results CSV",
            data=ci_df.to_csv(index=False),
            file_name="confidence_intervals.csv",
            mime="text/csv"
        )

    else:

        st.info(
            "No confidence intervals calculated in this session yet."
        )

    st.divider()

    # HYPOTHESIS TEST HISTORY
    st.subheader("Hypothesis Test History")

    if st.session_state.ht_history:

        ht_df = pd.DataFrame([
            {
                "Parameter": r["parameter"],
                "n": r["n"],
                "Test statistic": r.get(
                    "t_statistic",
                    r.get(
                        "chi2_statistic",
                        r.get("z_statistic")
                    )
                ),
                "p-value": r["p_value"],
                "α": r["alpha"],
                "Decision": r["decision"]
            }
            for r in st.session_state.ht_history
        ])

        st.dataframe(
            ht_df,
            use_container_width=True
        )

        st.download_button(
            "⬇️ Download hypothesis test results CSV",
            data=ht_df.to_csv(index=False),
            file_name="hypothesis_tests.csv",
            mime="text/csv"
        )

    else:

        st.info(
            "No hypothesis tests calculated in this session yet."
        )

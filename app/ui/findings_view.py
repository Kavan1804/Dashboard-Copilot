from __future__ import annotations

import streamlit as st
import pandas as pd


def render_findings(
    numeric_df: pd.DataFrame,
    categorical_df: pd.DataFrame,
    warnings_list: list[dict],
    outliers_df: pd.DataFrame,
    recommendations: list[dict],
    suspicious_df: pd.DataFrame,
    anomaly_df: pd.DataFrame,
    label_groups_df: pd.DataFrame,
) -> None:
    st.subheader("Quality Findings")

    left, right = st.columns([1.05, 0.95])

    with left:
        st.markdown("### Warnings")
        if warnings_list:
            for warning in warnings_list:
                severity = warning["severity"].lower()
                css_class = f"warning-{severity}"
                st.markdown(
                    f"""
                    <div class="{css_class}">
                        <strong>{warning['issue']}</strong><br>
                        {warning['details']}
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
        else:
            st.success("No major warnings detected.")

    with right:
        st.markdown("### Recommendations")
        if recommendations:
            for rec in recommendations:
                st.markdown(
                    f"""
                    <div class="rec-card">
                        <strong>[{rec['priority'].upper()}] {rec['column']}</strong><br>
                        {rec['recommendation']}
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
        else:
            st.success("No recommendations generated.")

    st.markdown("")

    st.markdown("<div class='section-card'>", unsafe_allow_html=True)
    st.markdown("### ML Cleaning Risk Ranking")
    if not anomaly_df.empty:
        st.dataframe(anomaly_df, use_container_width=True, height=280)
    else:
        st.info("Not enough columns available to compute anomaly ranking.")
    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("<div class='section-card'>", unsafe_allow_html=True)
    st.markdown("### Label Normalization Suggestions")
    if not label_groups_df.empty:
        st.dataframe(
    label_groups_df[
        ["column_name", "label_variants", "suggested_canonical_value", "variant_count"]
    ],
    use_container_width=True,
    height=240,
)
    else:
        st.info("No strong fuzzy label-grouping opportunities detected.")
    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("<div class='section-card'>", unsafe_allow_html=True)
    st.markdown("### Suspicious Value Detection")
    display_cols = [
    "column_name",
    "placeholder_count",
    "placeholder_pct",
    "placeholder_examples",
    "is_numeric_like",
    "invalid_numeric_count",
    "invalid_numeric_pct",
    "invalid_numeric_examples",
    "is_datetime_like",
    "invalid_datetime_count",
    "invalid_datetime_pct",
    "invalid_datetime_examples",
    "case_format_inconsistency",
    "inconsistency_examples",
    ]
    existing_cols = [col for col in display_cols if col in suspicious_df.columns]
    st.dataframe(suspicious_df[existing_cols], use_container_width=True, height=280)
    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("<div class='section-card'>", unsafe_allow_html=True)
    st.markdown("### Numeric Summary")
    if not numeric_df.empty:
        st.dataframe(numeric_df, use_container_width=True, height=280)
    else:
        st.info("No numeric columns found.")
    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("<div class='section-card'>", unsafe_allow_html=True)
    st.markdown("### Categorical Summary")
    if not categorical_df.empty:
        st.dataframe(categorical_df, use_container_width=True, height=280)
    else:
        st.info("No categorical/text-like columns found.")
    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("<div class='section-card'>", unsafe_allow_html=True)
    st.markdown("### Outlier Summary")
    if not outliers_df.empty:
        st.dataframe(outliers_df, use_container_width=True, height=250)
    else:
        st.info("No numeric columns available for outlier detection.")
    st.markdown("</div>", unsafe_allow_html=True)
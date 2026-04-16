from __future__ import annotations

import pandas as pd
import plotly.express as px
import streamlit as st


def render_charts(df: pd.DataFrame, missing_df: pd.DataFrame, outliers_df: pd.DataFrame) -> None:
    st.subheader("Charts")

    non_zero_missing = missing_df[missing_df["missing_count"] > 0]
    if not non_zero_missing.empty:
        st.markdown("<div class='section-card'>", unsafe_allow_html=True)
        st.markdown("### Missing Values by Column")
        fig = px.bar(
            non_zero_missing,
            x="column_name",
            y="missing_pct",
            title="Missing Percentage by Column",
        )
        fig.update_layout(height=420)
        st.plotly_chart(fig, use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)

    if not outliers_df.empty:
        flagged = outliers_df[outliers_df["outlier_count"] > 0]
        if not flagged.empty:
            st.markdown("<div class='section-card'>", unsafe_allow_html=True)
            st.markdown("### Outliers by Numeric Column")
            fig = px.bar(
                flagged,
                x="column_name",
                y="outlier_count",
                title="Outlier Count by Column",
            )
            fig.update_layout(height=420)
            st.plotly_chart(fig, use_container_width=True)
            st.markdown("</div>", unsafe_allow_html=True)

    numeric_cols = df.select_dtypes(include=["number"]).columns.tolist()
    if numeric_cols:
        st.markdown("<div class='section-card'>", unsafe_allow_html=True)
        st.markdown("### Distribution Explorer")
        selected_col = st.selectbox("Select numeric column", numeric_cols)
        fig = px.histogram(df, x=selected_col, title=f"Distribution of {selected_col}")
        fig.update_layout(height=420)
        st.plotly_chart(fig, use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)
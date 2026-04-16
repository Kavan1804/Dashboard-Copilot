from __future__ import annotations

import streamlit as st
import pandas as pd


def render_overview(df: pd.DataFrame, overview: dict, missing_df: pd.DataFrame) -> None:
    st.subheader("Dataset Overview")

    col1, col2, col3, col4, col5 = st.columns(5)
    col1.metric("Rows", overview["row_count"])
    col2.metric("Columns", overview["column_count"])
    col3.metric("Missing Cells", overview["missing_cells"])
    col4.metric("Duplicate Rows", overview["duplicate_rows"])
    col5.metric("Health Score", f'{overview["health_score"]}/100')

    st.markdown("")

    with st.container():
        st.markdown("<div class='section-card'>", unsafe_allow_html=True)
        st.markdown("### Data Preview")
        st.dataframe(df, use_container_width=True, height=280)
        st.markdown("</div>", unsafe_allow_html=True)

    with st.container():
        st.markdown("<div class='section-card'>", unsafe_allow_html=True)
        st.markdown("### Missing Values by Column")
        st.dataframe(missing_df, use_container_width=True, height=320)
        st.markdown("</div>", unsafe_allow_html=True)
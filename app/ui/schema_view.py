from __future__ import annotations

import streamlit as st
import pandas as pd


def render_schema(schema_df: pd.DataFrame) -> None:
    st.subheader("Schema Inference")

    display_df = schema_df.copy()

    preferred_order = [
        "column_name",
        "inferred_type",
        "dtype",
        "missing_pct",
        "unique_count",
        "unique_ratio",
        "sample_values",
    ]
    existing_cols = [col for col in preferred_order if col in display_df.columns]
    display_df = display_df[existing_cols]

    st.markdown("<div class='section-card'>", unsafe_allow_html=True)
    st.dataframe(display_df, use_container_width=True, height=420)
    st.markdown("</div>", unsafe_allow_html=True)
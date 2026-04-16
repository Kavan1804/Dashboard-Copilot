from __future__ import annotations

import streamlit as st

from core.loader import load_file
from core.profiler import profile_dataset
from core.report_generator import build_text_report, build_json_report
from ui.overview import render_overview
from ui.schema_view import render_schema
from ui.findings_view import render_findings
from ui.charts_view import render_charts
from ui.styles import apply_custom_styles


st.set_page_config(
    page_title="Smart Data Profiler",
    page_icon="📊",
    layout="wide",
)

apply_custom_styles()

st.markdown("# Smart Data Profiler")
st.markdown(
    "<div class='small-muted'>Upload a CSV or XLSX file to inspect schema, missingness, duplicates, outliers, and preprocessing recommendations.</div>",
    unsafe_allow_html=True,
)
st.markdown("")

with st.sidebar:
    st.header("Upload Dataset")
    uploaded_file = st.file_uploader("Choose a CSV or XLSX file", type=["csv", "xlsx"])

    st.header("Display Settings")
    preview_rows = st.slider("Preview rows", min_value=5, max_value=50, value=20, step=5)

if uploaded_file is not None:
    try:
        df = load_file(uploaded_file)
        profile = profile_dataset(df)

        text_report = build_text_report(profile)
        json_report = build_json_report(profile)

        with st.sidebar:
            st.header("Download Report")
            st.download_button(
                label="Download TXT Report",
                data=text_report,
                file_name="smart_data_profile_report.txt",
                mime="text/plain",
            )
            st.download_button(
                label="Download JSON Report",
                data=json_report,
                file_name="smart_data_profile_report.json",
                mime="application/json",
            )

        tab1, tab2, tab3, tab4 = st.tabs(["Overview", "Quality Findings", "Schema", "Charts"])

        with tab1:
                render_overview(df.head(preview_rows), profile["overview"], profile["missing"])

        with tab2:
            render_findings(
                profile["numeric_summary"],
                profile["categorical_summary"],
                profile["warnings"],
                profile["outliers"],
                profile["recommendations"],
                profile["suspicious_values"],
                profile["column_anomalies"],
                profile["label_normalization"],
            )

        with tab3:
            render_schema(profile["schema"])

        with tab4:
            render_charts(df, profile["missing"], profile["outliers"])

    except Exception as e:
        st.error(f"Error while processing file: {e}")
        st.exception(e)
else:
    st.info("Upload a CSV or XLSX dataset from the sidebar to generate a profiling report.")
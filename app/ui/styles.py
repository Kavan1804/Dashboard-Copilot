from __future__ import annotations

import streamlit as st


def apply_custom_styles() -> None:
    st.markdown(
        """
        <style>
        .block-container {
            max-width: 1100px;
            padding-top: 2rem;
            padding-bottom: 2rem;
        }

        h1 {
            font-size: 2.2rem !important;
            margin-bottom: 0.25rem !important;
        }

        h2, h3 {
            margin-top: 0.5rem !important;
            margin-bottom: 0.75rem !important;
        }

        p {
            font-size: 1rem !important;
        }

        [data-testid="stMetric"] {
            background-color: #f8fafc;
            border: 1px solid #e5e7eb;
            padding: 1rem;
            border-radius: 12px;
        }

        [data-testid="stMetricLabel"] {
            font-size: 0.95rem !important;
        }

        [data-testid="stMetricValue"] {
            font-size: 1.6rem !important;
        }

        .section-card {
            background: #ffffff;
            border: 1px solid #e5e7eb;
            border-radius: 14px;
            padding: 1rem 1rem 0.75rem 1rem;
            margin-bottom: 1rem;
        }

        .warning-high {
            background: #fef2f2;
            border-left: 6px solid #dc2626;
            padding: 0.9rem 1rem;
            border-radius: 10px;
            margin-bottom: 0.75rem;
            font-size: 1rem;
        }

        .warning-medium {
            background: #fffbeb;
            border-left: 6px solid #d97706;
            padding: 0.9rem 1rem;
            border-radius: 10px;
            margin-bottom: 0.75rem;
            font-size: 1rem;
        }

        .warning-low {
            background: #eff6ff;
            border-left: 6px solid #2563eb;
            padding: 0.9rem 1rem;
            border-radius: 10px;
            margin-bottom: 0.75rem;
            font-size: 1rem;
        }

        .rec-card {
            background: #f8fafc;
            border: 1px solid #e5e7eb;
            padding: 0.9rem 1rem;
            border-radius: 10px;
            margin-bottom: 0.75rem;
            font-size: 1rem;
        }

        .small-muted {
            color: #6b7280;
            font-size: 0.95rem;
        }

        div[data-testid="stDataFrame"] {
            border: 1px solid #e5e7eb;
            border-radius: 12px;
            overflow: hidden;
        }

        button[kind="secondary"] {
            border-radius: 10px !important;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
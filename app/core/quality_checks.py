from __future__ import annotations

import pandas as pd
from core.dirty_value_detection import get_cleaned_shadow_df


def compute_health_score(df: pd.DataFrame) -> int:
    if df.empty:
        return 0

    cleaned_df = get_cleaned_shadow_df(df)

    score = 100

    total_cells = cleaned_df.shape[0] * cleaned_df.shape[1]
    missing_ratio = (cleaned_df.isna().sum().sum() / total_cells) if total_cells else 0
    duplicate_ratio = (cleaned_df.duplicated().sum() / len(cleaned_df)) if len(cleaned_df) else 0

    score -= int(missing_ratio * 40)
    score -= int(duplicate_ratio * 30)

    constant_columns = 0
    for col in cleaned_df.columns:
        if cleaned_df[col].dropna().nunique() <= 1:
            constant_columns += 1

    if cleaned_df.shape[1] > 0:
        score -= int((constant_columns / cleaned_df.shape[1]) * 30)

    return max(0, min(100, score))


def dataset_quality_summary(df: pd.DataFrame) -> dict:
    cleaned_df = get_cleaned_shadow_df(df)

    total_cells = cleaned_df.shape[0] * cleaned_df.shape[1] if not cleaned_df.empty else 0
    missing_cells = int(cleaned_df.isna().sum().sum())
    duplicate_rows = int(cleaned_df.duplicated().sum())

    return {
        "row_count": int(cleaned_df.shape[0]),
        "column_count": int(cleaned_df.shape[1]),
        "missing_cells": missing_cells,
        "missing_pct": round((missing_cells / total_cells) * 100, 2) if total_cells else 0.0,
        "duplicate_rows": duplicate_rows,
        "health_score": compute_health_score(df),
    }


def missing_values_by_column(df: pd.DataFrame) -> pd.DataFrame:
    cleaned_df = get_cleaned_shadow_df(df)

    result = pd.DataFrame(
        {
            "column_name": cleaned_df.columns,
            "missing_count": cleaned_df.isna().sum().values,
            "missing_pct": (cleaned_df.isna().mean() * 100).round(2).values,
        }
    )
    return result.sort_values(by="missing_pct", ascending=False).reset_index(drop=True)
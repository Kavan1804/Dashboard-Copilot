from __future__ import annotations

import pandas as pd


def numeric_summary(df: pd.DataFrame) -> pd.DataFrame:
    numeric_cols = []

    for col in df.columns:
        series = df[col]

        if pd.api.types.is_numeric_dtype(series):
            numeric_cols.append(col)
            continue

        converted = pd.to_numeric(series, errors="coerce")
        if converted.notna().sum() > 0 and converted.notna().mean() >= 0.8:
            numeric_cols.append(col)

    if not numeric_cols:
        return pd.DataFrame()

    numeric_df = df[numeric_cols].copy()

    for col in numeric_cols:
        numeric_df[col] = pd.to_numeric(numeric_df[col], errors="coerce")

    summary = numeric_df.describe().T.reset_index()
    summary = summary.rename(columns={"index": "column_name"})
    summary["missing_count"] = numeric_df.isna().sum().values
    summary["missing_pct"] = (numeric_df.isna().mean() * 100).round(2).values

    return summary


def categorical_summary(df: pd.DataFrame) -> pd.DataFrame:
    rows = []

    for col in df.columns:
        series = df[col]

        converted = pd.to_numeric(series, errors="coerce")
        numeric_like = converted.notna().sum() > 0 and converted.notna().mean() >= 0.8

        if pd.api.types.is_numeric_dtype(series) or numeric_like:
            continue

        non_null = series.dropna()

        top_value = None
        top_count = 0

        if not non_null.empty:
            vc = non_null.astype(str).value_counts()
            top_value = vc.index[0]
            top_count = int(vc.iloc[0])

        rows.append(
            {
                "column_name": col,
                "unique_count": int(non_null.nunique()),
                "missing_count": int(series.isna().sum()),
                "missing_pct": round(series.isna().mean() * 100, 2),
                "top_value": top_value,
                "top_value_count": top_count,
            }
        )

    return pd.DataFrame(rows)
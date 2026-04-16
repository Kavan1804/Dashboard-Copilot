from __future__ import annotations

import pandas as pd


def detect_outliers_iqr(df: pd.DataFrame) -> pd.DataFrame:
    rows = []

    numeric_df = df.select_dtypes(include=["number"])

    for col in numeric_df.columns:
        series = numeric_df[col].dropna()

        if len(series) < 5:
            rows.append(
                {
                    "column_name": col,
                    "outlier_count": 0,
                    "outlier_pct": 0.0,
                    "lower_bound": None,
                    "upper_bound": None,
                }
            )
            continue

        q1 = series.quantile(0.25)
        q3 = series.quantile(0.75)
        iqr = q3 - q1

        lower_bound = q1 - 1.5 * iqr
        upper_bound = q3 + 1.5 * iqr

        mask = (series < lower_bound) | (series > upper_bound)
        outlier_count = int(mask.sum())
        outlier_pct = round((outlier_count / len(series)) * 100, 2)

        rows.append(
            {
                "column_name": col,
                "outlier_count": outlier_count,
                "outlier_pct": outlier_pct,
                "lower_bound": round(lower_bound, 3),
                "upper_bound": round(upper_bound, 3),
            }
        )

    return pd.DataFrame(rows)
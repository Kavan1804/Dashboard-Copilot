from __future__ import annotations

import warnings
import pandas as pd

from core.dirty_value_detection import cleaned_series_for_analysis
from core.column_roles import looks_like_identifier_column, looks_boolean_like


def uniqueness_ratio(series: pd.Series) -> float:
    non_null = cleaned_series_for_analysis(series).dropna()
    if len(non_null) == 0:
        return 0.0
    return non_null.nunique() / len(non_null)


def looks_datetime_like(series: pd.Series) -> bool:
    non_null = cleaned_series_for_analysis(series).dropna()
    if len(non_null) == 0:
        return False

    sample = non_null.astype(str).head(20)

    digit_ratio = sample.str.contains(r"\d", regex=True).mean()
    separator_ratio = sample.str.contains(r"[-/:]", regex=True).mean()

    col_name = str(series.name).lower() if series.name is not None else ""
    name_hint = any(token in col_name for token in ["date", "time", "timestamp", "day", "month", "year"])

    return bool(name_hint or (digit_ratio >= 0.6 and separator_ratio >= 0.4))


def try_datetime_ratio(series: pd.Series) -> float:
    non_null = cleaned_series_for_analysis(series).dropna()
    if len(non_null) == 0:
        return 0.0

    if not looks_datetime_like(series):
        return 0.0

    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        parsed = pd.to_datetime(non_null, errors="coerce")

    return parsed.notna().mean()


def try_numeric_ratio(series: pd.Series) -> float:
    non_null = cleaned_series_for_analysis(series).dropna()
    if len(non_null) == 0:
        return 0.0
    parsed = pd.to_numeric(non_null, errors="coerce")
    return parsed.notna().mean()


def infer_column_type(series: pd.Series) -> str:
    cleaned = cleaned_series_for_analysis(series)
    non_null = cleaned.dropna()

    if len(non_null) == 0:
        return "unknown"

    if pd.api.types.is_bool_dtype(series):
        return "boolean"

    if pd.api.types.is_datetime64_any_dtype(series):
        return "datetime"

    if looks_boolean_like(series):
        return "boolean"

    numeric_ratio = try_numeric_ratio(series)
    datetime_ratio = try_datetime_ratio(series)
    unique_ratio = uniqueness_ratio(series)

    string_lengths = non_null.astype(str).str.len()
    avg_length = string_lengths.mean()

    if looks_like_identifier_column(non_null, str(series.name)):
        return "identifier-like"

    if datetime_ratio >= 0.8:
        return "datetime"

    if numeric_ratio >= 0.9:
        return "numeric"

    if avg_length > 40:
        return "text"

    if non_null.nunique() <= max(20, len(non_null) * 0.2):
        return "categorical"

    if unique_ratio > 0.8:
        return "categorical"

    return "text"


def build_schema_summary(df: pd.DataFrame) -> pd.DataFrame:
    rows = []

    for col in df.columns:
        original_series = df[col]
        cleaned_series = cleaned_series_for_analysis(original_series)
        non_null = cleaned_series.dropna()

        rows.append(
            {
                "column_name": col,
                "inferred_type": infer_column_type(original_series),
                "dtype": str(original_series.dtype),
                "non_null_count": int(cleaned_series.notna().sum()),
                "missing_count": int(cleaned_series.isna().sum()),
                "missing_pct": round(cleaned_series.isna().mean() * 100, 2),
                "unique_count": int(non_null.nunique()),
                "unique_ratio": round(uniqueness_ratio(original_series), 4),
                "sample_values": ", ".join(map(str, non_null.astype(str).head(3).tolist())),
            }
        )

    return pd.DataFrame(rows)
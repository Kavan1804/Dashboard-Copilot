from __future__ import annotations

import warnings
import pandas as pd


PLACEHOLDER_TOKENS = {
    "",
    " ",
    "unknown",
    "unk",
    "n/a",
    "na",
    "null",
    "none",
    "missing",
    "not available",
    "not_applicable",
    "not applicable",
    "error",
    "err",
    "?",
    "-",
    "--",
    "nan",
}


BOOLEAN_TRUE_VALUES = {"true", "yes", "y", "1", "t"}
BOOLEAN_FALSE_VALUES = {"false", "no", "n", "0", "f"}


def normalize_string_value(value) -> str:
    if pd.isna(value):
        return ""
    return str(value).strip().lower()


def is_placeholder_token(value) -> bool:
    return normalize_string_value(value) in PLACEHOLDER_TOKENS


def cleaned_series_for_analysis(series: pd.Series) -> pd.Series:
    def transform(value):
        if pd.isna(value):
            return pd.NA
        text = str(value).strip()
        if text.lower() in PLACEHOLDER_TOKENS:
            return pd.NA
        return text

    return series.apply(transform)


def looks_datetime_like(series: pd.Series) -> bool:
    cleaned = cleaned_series_for_analysis(series).dropna()
    if cleaned.empty:
        return False

    sample = cleaned.astype(str).head(30)

    digit_ratio = sample.str.contains(r"\d", regex=True).mean()
    separator_ratio = sample.str.contains(r"[-/:]", regex=True).mean()

    col_name = str(series.name).lower() if series.name is not None else ""
    name_hint = any(token in col_name for token in ["date", "time", "timestamp", "day", "month", "year"])

    return bool(name_hint or (digit_ratio >= 0.6 and separator_ratio >= 0.4))


def looks_boolean_like(series: pd.Series) -> bool:
    cleaned = cleaned_series_for_analysis(series).dropna()
    if cleaned.empty:
        return False

    values = set(cleaned.astype(str).str.lower().unique())
    allowed = BOOLEAN_TRUE_VALUES | BOOLEAN_FALSE_VALUES
    return values.issubset(allowed)


def numeric_like_stats(series: pd.Series) -> dict:
    cleaned = cleaned_series_for_analysis(series).dropna()

    if cleaned.empty:
        return {
            "is_numeric_like": False,
            "numeric_parse_success_rate": 0.0,
            "invalid_numeric_count": 0,
            "invalid_numeric_pct": 0.0,
            "invalid_numeric_examples": [],
        }

    parsed = pd.to_numeric(cleaned, errors="coerce")
    success_rate = parsed.notna().mean()

    is_numeric_like = bool(
        pd.api.types.is_numeric_dtype(series) or success_rate >= 0.6
    )

    if not is_numeric_like:
        return {
            "is_numeric_like": False,
            "numeric_parse_success_rate": round(float(success_rate), 4),
            "invalid_numeric_count": 0,
            "invalid_numeric_pct": 0.0,
            "invalid_numeric_examples": [],
        }

    invalid_mask = parsed.isna()
    invalid_values = cleaned[invalid_mask]
    invalid_count = int(invalid_mask.sum())
    invalid_pct = round((invalid_count / len(cleaned)) * 100, 2) if len(cleaned) else 0.0

    return {
        "is_numeric_like": True,
        "numeric_parse_success_rate": round(float(success_rate), 4),
        "invalid_numeric_count": invalid_count,
        "invalid_numeric_pct": invalid_pct,
        "invalid_numeric_examples": invalid_values.astype(str).value_counts().head(5).index.tolist(),
    }


def datetime_like_stats(series: pd.Series) -> dict:
    cleaned = cleaned_series_for_analysis(series).dropna()

    if cleaned.empty:
        return {
            "is_datetime_like": False,
            "datetime_parse_success_rate": 0.0,
            "invalid_datetime_count": 0,
            "invalid_datetime_pct": 0.0,
            "invalid_datetime_examples": [],
        }

    if not looks_datetime_like(series):
        return {
            "is_datetime_like": False,
            "datetime_parse_success_rate": 0.0,
            "invalid_datetime_count": 0,
            "invalid_datetime_pct": 0.0,
            "invalid_datetime_examples": [],
        }

    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        parsed = pd.to_datetime(cleaned, errors="coerce")

    success_rate = parsed.notna().mean()
    is_datetime_like = bool(pd.api.types.is_datetime64_any_dtype(series) or success_rate >= 0.6)

    if not is_datetime_like:
        return {
            "is_datetime_like": False,
            "datetime_parse_success_rate": round(float(success_rate), 4),
            "invalid_datetime_count": 0,
            "invalid_datetime_pct": 0.0,
            "invalid_datetime_examples": [],
        }

    invalid_mask = parsed.isna()
    invalid_values = cleaned[invalid_mask]
    invalid_count = int(invalid_mask.sum())
    invalid_pct = round((invalid_count / len(cleaned)) * 100, 2) if len(cleaned) else 0.0

    return {
        "is_datetime_like": True,
        "datetime_parse_success_rate": round(float(success_rate), 4),
        "invalid_datetime_count": invalid_count,
        "invalid_datetime_pct": invalid_pct,
        "invalid_datetime_examples": invalid_values.astype(str).value_counts().head(5).index.tolist(),
    }


def categorical_inconsistency_stats(series: pd.Series) -> dict:
    cleaned = cleaned_series_for_analysis(series).dropna()
    if cleaned.empty:
        return {
            "case_format_inconsistency": False,
            "example_groups": [],
        }

    if pd.api.types.is_numeric_dtype(series) or looks_boolean_like(series) or looks_datetime_like(series):
        return {
            "case_format_inconsistency": False,
            "example_groups": [],
        }

    raw_non_null = series.dropna().astype(str).str.strip()
    raw_unique = set(raw_non_null.unique())
    lowered_unique = set(raw_non_null.str.lower().unique())

    case_format_inconsistency = len(raw_unique) > len(lowered_unique)

    groups = []
    if case_format_inconsistency:
        temp = pd.DataFrame(
            {
                "raw": raw_non_null,
                "normalized": raw_non_null.str.lower(),
            }
        )
        grouped = temp.groupby("normalized")["raw"].unique()
        for _, vals in grouped.items():
            vals = list(vals)
            if len(vals) > 1:
                groups.append(vals)

    return {
        "case_format_inconsistency": case_format_inconsistency,
        "example_groups": groups[:5],
    }


def detect_suspicious_values(df: pd.DataFrame) -> pd.DataFrame:
    rows = []

    for col in df.columns:
        series = df[col]
        total_count = len(series)

        placeholder_mask = series.apply(is_placeholder_token) if total_count > 0 else pd.Series(dtype=bool)
        placeholder_count = int(placeholder_mask.sum()) if total_count else 0
        placeholder_pct = round((placeholder_count / total_count) * 100, 2) if total_count else 0.0

        placeholder_examples = (
            series[placeholder_mask]
            .astype(str)
            .str.strip()
            .value_counts()
            .head(5)
            .index.tolist()
            if placeholder_count > 0
            else []
        )

        numeric_stats = numeric_like_stats(series)
        datetime_stats = datetime_like_stats(series)
        inconsistency_stats = categorical_inconsistency_stats(series)

        rows.append(
            {
                "column_name": col,
                "placeholder_count": placeholder_count,
                "placeholder_pct": placeholder_pct,
                "placeholder_examples": ", ".join(placeholder_examples),
                "is_numeric_like": numeric_stats["is_numeric_like"],
                "numeric_parse_success_rate": numeric_stats["numeric_parse_success_rate"],
                "invalid_numeric_count": numeric_stats["invalid_numeric_count"],
                "invalid_numeric_pct": numeric_stats["invalid_numeric_pct"],
                "invalid_numeric_examples": ", ".join(numeric_stats["invalid_numeric_examples"]),
                "is_datetime_like": datetime_stats["is_datetime_like"],
                "datetime_parse_success_rate": datetime_stats["datetime_parse_success_rate"],
                "invalid_datetime_count": datetime_stats["invalid_datetime_count"],
                "invalid_datetime_pct": datetime_stats["invalid_datetime_pct"],
                "invalid_datetime_examples": ", ".join(datetime_stats["invalid_datetime_examples"]),
                "case_format_inconsistency": inconsistency_stats["case_format_inconsistency"],
                "inconsistency_examples": " | ".join(
                    [", ".join(group) for group in inconsistency_stats["example_groups"]]
                ),
            }
        )

    return pd.DataFrame(rows)


def get_cleaned_shadow_df(df: pd.DataFrame) -> pd.DataFrame:
    cleaned_df = df.copy()
    for col in cleaned_df.columns:
        cleaned_df[col] = cleaned_series_for_analysis(cleaned_df[col])
    return cleaned_df
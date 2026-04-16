from __future__ import annotations

import pandas as pd


BOOLEAN_TRUE_VALUES = {"true", "yes", "y", "1", "t"}
BOOLEAN_FALSE_VALUES = {"false", "no", "n", "0", "f"}


def looks_like_identifier_column(series: pd.Series, column_name: str) -> bool:
    non_null = series.dropna().astype(str).str.strip()

    if non_null.empty:
        return False

    unique_ratio = non_null.nunique() / len(non_null)
    avg_length = non_null.str.len().mean()

    col_name = str(column_name).lower().strip()

    name_hint = any(
        token in col_name
        for token in [
            "id",
            "uuid",
            "key",
            "code",
            "ref",
            "reference",
            "number",
            "no",
            "num",
            "txn",
            "account",
            "acct",
            "customer",
            "cust",
            "user",
            "member",
            "invoice",
            "order",
            "booking",
            "record",
            "serial",
        ]
    )

    mixed_alpha_num_ratio = non_null.str.contains(r"(?=.*[A-Za-z])(?=.*\d)", regex=True).mean()
    delimiter_ratio = non_null.str.contains(r"[_\-/]", regex=True).mean()
    repeated_value_ratio = non_null.value_counts(normalize=True).iloc[0]
    numeric_like_ratio = pd.to_numeric(non_null, errors="coerce").notna().mean()

    score = 0

    if unique_ratio >= 0.98:
        score += 3
    elif unique_ratio >= 0.95:
        score += 2

    if mixed_alpha_num_ratio >= 0.5:
        score += 2

    if delimiter_ratio >= 0.3:
        score += 1

    if name_hint:
        score += 1

    if numeric_like_ratio >= 0.95 and unique_ratio >= 0.95:
        score += 1

    if repeated_value_ratio <= 0.02:
        score += 1

    if 4 <= avg_length <= 30:
        score += 1

    return score >= 4


def looks_boolean_like(series: pd.Series) -> bool:
    non_null = series.dropna().astype(str).str.strip().str.lower()

    if non_null.empty:
        return False

    values = set(non_null.unique())
    allowed = BOOLEAN_TRUE_VALUES | BOOLEAN_FALSE_VALUES
    return values.issubset(allowed)
from __future__ import annotations

import re
import pandas as pd
from rapidfuzz import fuzz

from core.column_roles import looks_like_identifier_column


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


def is_placeholder(value) -> bool:
    if pd.isna(value):
        return True
    return str(value).strip().lower() in PLACEHOLDER_TOKENS


def normalize_for_matching(value: str) -> str:
    value = str(value).strip()
    value = re.sub(r"([a-z])([A-Z])", r"\1 \2", value)
    value = value.lower()
    value = re.sub(r"[_\-]+", " ", value)
    value = re.sub(r"\s+", " ", value)
    value = re.sub(r"[^a-z0-9 ]", "", value)
    return value.strip()


def is_label_normalization_candidate(series: pd.Series, column_name: str, unique_count: int) -> bool:
    if pd.api.types.is_numeric_dtype(series):
        return False

    if unique_count < 2 or unique_count > 60:
        return False

    if looks_like_identifier_column(series, column_name):
        return False

    return True


def choose_canonical_label(values: list[str], series: pd.Series) -> str:
    value_counts = series.astype(str).str.strip().value_counts()

    ranked = sorted(
        values,
        key=lambda x: (
            -int(value_counts.get(str(x).strip(), 0)),
            len(str(x).strip()),
            str(x).lower(),
        ),
    )
    return str(ranked[0]).strip()


def similarity_score(a: str, b: str) -> float:
    a_norm = normalize_for_matching(a)
    b_norm = normalize_for_matching(b)

    if not a_norm or not b_norm:
        return 0.0

    scores = [
        fuzz.ratio(a_norm, b_norm),
        fuzz.partial_ratio(a_norm, b_norm),
        fuzz.token_sort_ratio(a_norm, b_norm),
        fuzz.token_set_ratio(a_norm, b_norm),
    ]
    return max(scores)


def build_similarity_groups(unique_values: list[str], threshold: int = 88) -> list[list[str]]:
    groups = []
    used = set()

    for i, value in enumerate(unique_values):
        if value in used:
            continue

        current_group = [value]
        used.add(value)

        for j in range(i + 1, len(unique_values)):
            other = unique_values[j]
            if other in used:
                continue

            score = similarity_score(value, other)
            if score >= threshold:
                current_group.append(other)
                used.add(other)

        if len(current_group) > 1:
            groups.append(current_group)

    return groups


def detect_label_normalization_opportunities(
    df: pd.DataFrame,
    schema_df: pd.DataFrame,
    max_unique_values: int = 60,
    similarity_threshold: int = 88,
) -> pd.DataFrame:
    rows = []

    for col in df.columns:
        raw_series = df[col]
        non_null = raw_series[~raw_series.apply(is_placeholder)].dropna().astype(str).str.strip()

        if non_null.empty:
            continue

        unique_values = sorted(non_null.unique().tolist())
        unique_count = len(unique_values)

        if unique_count < 2 or unique_count > max_unique_values:
            continue

        if not is_label_normalization_candidate(raw_series, col, unique_count):
            continue

        groups = build_similarity_groups(unique_values, threshold=similarity_threshold)

        for group in groups:
            canonical = choose_canonical_label(group, non_null)

            rows.append(
                {
                    "column_name": col,
                    "label_variants": " | ".join(group),
                    "suggested_canonical_value": canonical,
                    "variant_count": len(group),
                }
            )

    if not rows:
        return pd.DataFrame(
            columns=[
                "column_name",
                "label_variants",
                "suggested_canonical_value",
                "variant_count",
            ]
        )

    result = pd.DataFrame(rows)
    result = result.sort_values(
        by=["column_name", "variant_count", "suggested_canonical_value"],
        ascending=[True, False, True],
    ).reset_index(drop=True)

    return result
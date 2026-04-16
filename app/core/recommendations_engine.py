from __future__ import annotations

import pandas as pd


def generate_recommendations(
    df: pd.DataFrame,
    schema_df: pd.DataFrame,
    warnings_list: list[dict],
    outliers_df: pd.DataFrame,
    suspicious_df: pd.DataFrame,
    label_groups_df: pd.DataFrame | None = None,
) -> list[dict]:
    recommendations = []

    for _, row in schema_df.iterrows():
        col = row["column_name"]
        inferred_type = row["inferred_type"]
        missing_pct = row["missing_pct"]
        unique_count = row["unique_count"]

        if missing_pct >= 30:
            recommendations.append(
                {
                    "priority": "high",
                    "column": col,
                    "recommendation": f"Column '{col}' has high missingness ({missing_pct}%). Consider dropping it if it is not business-critical, or use a careful imputation strategy.",
                }
            )
        elif missing_pct >= 10:
            recommendations.append(
                {
                    "priority": "medium",
                    "column": col,
                    "recommendation": f"Column '{col}' has moderate missingness ({missing_pct}%). Consider imputing values before downstream analysis.",
                }
            )

        if inferred_type == "identifier-like":
            recommendations.append(
                {
                    "priority": "medium",
                    "column": col,
                    "recommendation": f"Column '{col}' looks identifier-like. Use it as a record key only, and exclude it from most aggregations, feature engineering, and chart axes.",
                }
            )

        if unique_count <= 1:
            recommendations.append(
                {
                    "priority": "medium",
                    "column": col,
                    "recommendation": f"Column '{col}' is constant or near-constant. Consider removing it because it adds little analytical value.",
                }
            )

        if inferred_type == "boolean":
            recommendations.append(
                {
                    "priority": "low",
                    "column": col,
                    "recommendation": f"Column '{col}' appears boolean-like. Standardize values into a single representation such as True/False or 1/0.",
                }
            )

    for _, row in suspicious_df.iterrows():
        col = row["column_name"]

        if row["placeholder_count"] > 0:
            recommendations.append(
                {
                    "priority": "high",
                    "column": col,
                    "recommendation": f"Column '{col}' contains placeholder values such as {row['placeholder_examples']}. Convert these to nulls before further processing.",
                }
            )

        if bool(row["is_numeric_like"]) and float(row["invalid_numeric_pct"]) > 0:
            recommendations.append(
                {
                    "priority": "high",
                    "column": col,
                    "recommendation": f"Column '{col}' is numeric-like but contains invalid values such as {row['invalid_numeric_examples']}. Clean the bad tokens and convert the column to numeric.",
                }
            )

        if bool(row["is_datetime_like"]) and float(row["invalid_datetime_pct"]) > 0:
            recommendations.append(
                {
                    "priority": "high",
                    "column": col,
                    "recommendation": f"Column '{col}' is datetime-like but contains invalid values such as {row['invalid_datetime_examples']}. Clean the bad tokens and convert the column to datetime.",
                }
            )

        if bool(row["case_format_inconsistency"]):
            recommendations.append(
                {
                    "priority": "medium",
                    "column": col,
                    "recommendation": f"Column '{col}' contains inconsistent category labels. Standardize casing, spacing, and label formatting.",
                }
            )

    if int(df.duplicated().sum()) > 0:
        recommendations.append(
            {
                "priority": "high",
                "column": "dataset",
                "recommendation": "Duplicate rows were detected. Review and remove duplicates before downstream analysis.",
            }
        )

    if not outliers_df.empty:
        flagged = outliers_df[outliers_df["outlier_count"] > 0]
        for _, row in flagged.iterrows():
            recommendations.append(
                {
                    "priority": "medium",
                    "column": row["column_name"],
                    "recommendation": f"Column '{row['column_name']}' contains potential outliers. Review extreme values before modeling or aggregation.",
                }
            )
    
    if label_groups_df is not None and not label_groups_df.empty:
        for _, row in label_groups_df.iterrows():
            recommendations.append(
                {
                    "priority": "medium",
                    "column": row["column_name"],
                    "recommendation": f"Column '{row['column_name']}' contains similar label variants ({row['label_variants']}). Consider standardizing them to '{row['suggested_canonical_value']}'.",
                }
            )

    return recommendations
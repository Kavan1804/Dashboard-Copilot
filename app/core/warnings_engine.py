from __future__ import annotations

import pandas as pd


def generate_warnings(
    df: pd.DataFrame,
    schema_df: pd.DataFrame,
    suspicious_df: pd.DataFrame,
    anomaly_df: pd.DataFrame | None = None,
) -> list[dict]:
    warnings = []

    duplicate_rows = int(df.duplicated().sum())
    if duplicate_rows > 0:
        warnings.append(
            {
                "severity": "high",
                "issue": "Duplicate rows detected",
                "details": f"{duplicate_rows} duplicate rows found in the dataset.",
            }
        )

    for _, row in schema_df.iterrows():
        col = row["column_name"]
        inferred_type = row["inferred_type"]
        missing_pct = row["missing_pct"]
        unique_ratio = row["unique_ratio"]

        if missing_pct >= 30:
            warnings.append(
                {
                    "severity": "high",
                    "issue": "High missingness",
                    "details": f"Column '{col}' has {missing_pct}% missing values after cleaning placeholder tokens.",
                }
            )
        elif missing_pct >= 10:
            warnings.append(
                {
                    "severity": "medium",
                    "issue": "Moderate missingness",
                    "details": f"Column '{col}' has {missing_pct}% missing values after cleaning placeholder tokens.",
                }
            )

        if inferred_type == "identifier-like":
            warnings.append(
                {
                    "severity": "low",
                    "issue": "Identifier-like column",
                    "details": f"Column '{col}' appears identifier-like and should usually be excluded from modeling features and most visual encodings.",
                }
            )

        if inferred_type == "categorical" and unique_ratio > 0.8:
            warnings.append(
                {
                    "severity": "medium",
                    "issue": "High-cardinality categorical column",
                    "details": f"Column '{col}' is categorical-like but has high uniqueness.",
                }
            )

        if row["unique_count"] <= 1:
            warnings.append(
                {
                    "severity": "medium",
                    "issue": "Constant or near-constant column",
                    "details": f"Column '{col}' has only one unique non-null value.",
                }
            )

    for _, row in suspicious_df.iterrows():
        col = row["column_name"]

        if row["placeholder_count"] > 0:
            warnings.append(
                {
                    "severity": "medium",
                    "issue": "Suspicious placeholder values",
                    "details": f"Column '{col}' contains {int(row['placeholder_count'])} placeholder-like values such as {row['placeholder_examples']}.",
                }
            )

        if bool(row["is_numeric_like"]) and float(row["invalid_numeric_pct"]) > 0:
            severity = "high" if float(row["invalid_numeric_pct"]) >= 10 else "medium"
            warnings.append(
                {
                    "severity": severity,
                    "issue": "Numeric type contamination",
                    "details": f"Column '{col}' is numeric-like but {row['invalid_numeric_pct']}% of cleaned values are invalid numeric entries, such as {row['invalid_numeric_examples']}.",
                }
            )

        if bool(row["is_datetime_like"]) and float(row["invalid_datetime_pct"]) > 0:
            severity = "high" if float(row["invalid_datetime_pct"]) >= 10 else "medium"
            warnings.append(
                {
                    "severity": severity,
                    "issue": "Datetime type contamination",
                    "details": f"Column '{col}' is datetime-like but {row['invalid_datetime_pct']}% of cleaned values are invalid datetime entries, such as {row['invalid_datetime_examples']}.",
                }
            )

        if bool(row["case_format_inconsistency"]):
            warnings.append(
                {
                    "severity": "medium",
                    "issue": "Inconsistent categorical labels",
                    "details": f"Column '{col}' contains label variants that differ by case or formatting, for example: {row['inconsistency_examples']}.",
                }
            )

    if anomaly_df is not None and not anomaly_df.empty:
        top_anomalies = anomaly_df.head(3)
        for _, row in top_anomalies.iterrows():
            if row["anomaly_label"] == "anomalous":
                warnings.append(
                    {
                        "severity": "low",
                        "issue": "ML cleaning-risk signal",
                        "details": f"Column '{row['column_name']}' was ranked as unusually risky for cleaning by the anomaly scoring model.",
                    }
                )

    return warnings
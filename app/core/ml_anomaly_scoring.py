from __future__ import annotations

import pandas as pd
from sklearn.ensemble import IsolationForest


def build_column_feature_table(
    df: pd.DataFrame,
    schema_df: pd.DataFrame,
    suspicious_df: pd.DataFrame,
    outliers_df: pd.DataFrame,
) -> pd.DataFrame:
    rows = []

    schema_map = schema_df.set_index("column_name").to_dict(orient="index")
    suspicious_map = suspicious_df.set_index("column_name").to_dict(orient="index")
    outlier_map = (
        outliers_df.set_index("column_name").to_dict(orient="index")
        if not outliers_df.empty and "column_name" in outliers_df.columns
        else {}
    )

    for col in df.columns:
        schema_row = schema_map.get(col, {})
        suspicious_row = suspicious_map.get(col, {})
        outlier_row = outlier_map.get(col, {})

        inferred_type = str(schema_row.get("inferred_type", "unknown"))
        is_identifier_like = float(inferred_type == "identifier-like")

        missing_pct = float(schema_row.get("missing_pct", 0.0))
        placeholder_pct = float(suspicious_row.get("placeholder_pct", 0.0))
        invalid_numeric_pct = float(suspicious_row.get("invalid_numeric_pct", 0.0))
        invalid_datetime_pct = float(suspicious_row.get("invalid_datetime_pct", 0.0))
        inconsistency_flag = float(bool(suspicious_row.get("case_format_inconsistency", False)))
        outlier_pct = float(outlier_row.get("outlier_pct", 0.0))
        constant_flag = float(schema_row.get("unique_count", 0) <= 1)

        # cleaning-oriented risk score input features
        rows.append(
            {
                "column_name": col,
                "missing_pct": missing_pct,
                "placeholder_pct": placeholder_pct,
                "invalid_numeric_pct": invalid_numeric_pct,
                "invalid_datetime_pct": invalid_datetime_pct,
                "case_format_inconsistency": inconsistency_flag,
                "outlier_pct": outlier_pct,
                "is_constant": constant_flag,
                "is_identifier_like": is_identifier_like,
            }
        )

    return pd.DataFrame(rows)


def score_column_anomalies(
    df: pd.DataFrame,
    schema_df: pd.DataFrame,
    suspicious_df: pd.DataFrame,
    outliers_df: pd.DataFrame,
) -> pd.DataFrame:
    feature_df = build_column_feature_table(df, schema_df, suspicious_df, outliers_df)

    if feature_df.empty:
        return pd.DataFrame()

    result = feature_df.copy()

    # identifiers should not be treated as high cleaning-risk just for being unique
    non_identifier_df = feature_df[feature_df["is_identifier_like"] == 0].copy()

    if len(non_identifier_df) < 3:
        result["anomaly_label"] = "normal"
        result["anomaly_score"] = 0.0
        result = result.sort_values(by="column_name").reset_index(drop=True)
        result["anomaly_rank"] = result.index + 1
        return result[
            [
                "anomaly_rank",
                "column_name",
                "anomaly_label",
                "anomaly_score",
                "missing_pct",
                "placeholder_pct",
                "invalid_numeric_pct",
                "invalid_datetime_pct",
                "case_format_inconsistency",
                "outlier_pct",
                "is_constant",
                "is_identifier_like",
            ]
        ]

    model_features = non_identifier_df.drop(columns=["column_name"]).copy()

    model = IsolationForest(
        n_estimators=200,
        contamination="auto",
        random_state=42,
    )
    model.fit(model_features)

    raw_pred = model.predict(model_features)
    raw_score = model.decision_function(model_features)

    non_identifier_df["anomaly_label"] = ["anomalous" if p == -1 else "normal" for p in raw_pred]
    non_identifier_df["anomaly_score"] = -raw_score

    result = result.merge(
        non_identifier_df[["column_name", "anomaly_label", "anomaly_score"]],
        on="column_name",
        how="left",
    )

    result["anomaly_label"] = result["anomaly_label"].fillna("normal")
    result["anomaly_score"] = result["anomaly_score"].fillna(-1.0)

    # push identifiers down unless they actually have real cleaning problems
    identifier_mask = result["is_identifier_like"] == 1
    result.loc[identifier_mask, "anomaly_score"] = result.loc[identifier_mask, [
        "missing_pct",
        "placeholder_pct",
        "invalid_numeric_pct",
        "invalid_datetime_pct",
        "outlier_pct",
    ]].sum(axis=1) / 100.0

    result = result.sort_values(by="anomaly_score", ascending=False).reset_index(drop=True)
    result["anomaly_rank"] = result.index + 1
    result["anomaly_score"] = result["anomaly_score"].round(4)

    return result[
        [
            "anomaly_rank",
            "column_name",
            "anomaly_label",
            "anomaly_score",
            "missing_pct",
            "placeholder_pct",
            "invalid_numeric_pct",
            "invalid_datetime_pct",
            "case_format_inconsistency",
            "outlier_pct",
            "is_constant",
            "is_identifier_like",
        ]
    ]
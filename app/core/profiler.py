from __future__ import annotations

from core.quality_checks import dataset_quality_summary, missing_values_by_column
from core.schema_inference import build_schema_summary
from core.stats import numeric_summary, categorical_summary
from core.warnings_engine import generate_warnings
from core.outlier_detection import detect_outliers_iqr
from core.recommendations_engine import generate_recommendations
from core.dirty_value_detection import detect_suspicious_values, get_cleaned_shadow_df
from core.ml_anomaly_scoring import score_column_anomalies
from core.label_normalization import detect_label_normalization_opportunities


def profile_dataset(df):
    cleaned_df = get_cleaned_shadow_df(df)
    schema_df = build_schema_summary(df)
    suspicious_df = detect_suspicious_values(df)
    outliers_df = detect_outliers_iqr(cleaned_df)
    anomaly_df = score_column_anomalies(df, schema_df, suspicious_df, outliers_df)
    label_groups_df = detect_label_normalization_opportunities(df, schema_df)
    warnings_list = generate_warnings(df, schema_df, suspicious_df, anomaly_df)

    return {
        "raw_df": df,
        "clean_df": cleaned_df,
        "overview": dataset_quality_summary(df),
        "schema": schema_df,
        "missing": missing_values_by_column(df),
        "numeric_summary": numeric_summary(cleaned_df),
        "categorical_summary": categorical_summary(cleaned_df),
        "warnings": warnings_list,
        "outliers": outliers_df,
        "recommendations": generate_recommendations(
            df, schema_df, warnings_list, outliers_df, suspicious_df, label_groups_df
        ),
        "suspicious_values": suspicious_df,
        "column_anomalies": anomaly_df,
        "label_normalization": label_groups_df,
    }
from __future__ import annotations

import json
from io import StringIO


def build_text_report(profile: dict) -> str:
    buffer = StringIO()

    overview = profile["overview"]
    warnings_list = profile["warnings"]
    recommendations = profile["recommendations"]

    buffer.write("SMART DATA PROFILER REPORT\n")
    buffer.write("=" * 40 + "\n\n")

    buffer.write("OVERVIEW\n")
    buffer.write("-" * 20 + "\n")
    buffer.write(f"Rows: {overview['row_count']}\n")
    buffer.write(f"Columns: {overview['column_count']}\n")
    buffer.write(f"Missing Cells: {overview['missing_cells']}\n")
    buffer.write(f"Missing %: {overview['missing_pct']}\n")
    buffer.write(f"Duplicate Rows: {overview['duplicate_rows']}\n")
    buffer.write(f"Health Score: {overview['health_score']}/100\n\n")

    buffer.write("WARNINGS\n")
    buffer.write("-" * 20 + "\n")
    if warnings_list:
        for item in warnings_list:
            buffer.write(f"[{item['severity'].upper()}] {item['issue']}: {item['details']}\n")
    else:
        buffer.write("No major warnings detected.\n")
    buffer.write("\n")

    buffer.write("RECOMMENDATIONS\n")
    buffer.write("-" * 20 + "\n")
    if recommendations:
        for item in recommendations:
            buffer.write(
                f"[{item['priority'].upper()}] {item['column']}: {item['recommendation']}\n"
            )
    else:
        buffer.write("No recommendations generated.\n")
    buffer.write("\n")

    buffer.write("SCHEMA SUMMARY\n")
    buffer.write("-" * 20 + "\n")
    buffer.write(profile["schema"].to_string(index=False))
    buffer.write("\n\n")

    buffer.write("MISSING VALUES\n")
    buffer.write("-" * 20 + "\n")
    buffer.write(profile["missing"].to_string(index=False))
    buffer.write("\n\n")

    buffer.write("NUMERIC SUMMARY\n")
    buffer.write("-" * 20 + "\n")
    if not profile["numeric_summary"].empty:
        buffer.write(profile["numeric_summary"].to_string(index=False))
    else:
        buffer.write("No numeric columns found.")
    buffer.write("\n\n")

    buffer.write("CATEGORICAL SUMMARY\n")
    buffer.write("-" * 20 + "\n")
    if not profile["categorical_summary"].empty:
        buffer.write(profile["categorical_summary"].to_string(index=False))
    else:
        buffer.write("No categorical columns found.")
    buffer.write("\n\n")

    buffer.write("OUTLIER SUMMARY\n")
    buffer.write("-" * 20 + "\n")
    if not profile["outliers"].empty:
        buffer.write(profile["outliers"].to_string(index=False))
    else:
        buffer.write("No outlier summary available.")
    buffer.write("\n")

    return buffer.getvalue()


def build_json_report(profile: dict) -> str:
    payload = {
        "overview": profile["overview"],
        "warnings": profile["warnings"],
        "recommendations": profile["recommendations"],
        "schema": profile["schema"].to_dict(orient="records"),
        "missing": profile["missing"].to_dict(orient="records"),
        "numeric_summary": profile["numeric_summary"].to_dict(orient="records"),
        "categorical_summary": profile["categorical_summary"].to_dict(orient="records"),
        "outliers": profile["outliers"].to_dict(orient="records"),
    }
    return json.dumps(payload, indent=2, default=str)
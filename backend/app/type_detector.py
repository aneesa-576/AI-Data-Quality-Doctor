import pandas as pd
import re


def detect_column_type(series):
    values = series.dropna()

    if values.empty:
        return "unknown"

    column_name = str(series.name).lower()

    # Email detection
    if "email" in column_name:
        return "email"

    # Phone detection
    if any(
        word in column_name
        for word in ["phone", "mobile", "contact"]
    ):
        return "phone"

    # Date detection
    if any(
        word in column_name
        for word in ["date", "time", "dob"]
    ):
        converted = pd.to_datetime(
            values,
            errors="coerce"
        )

        if converted.notna().mean() >= 0.8:
            return "datetime"

    # Boolean detection
    unique_values = set(
        values.astype(str).str.lower().unique()
    )

    boolean_values = {
        "true",
        "false",
        "yes",
        "no"
    }

    if unique_values.issubset(boolean_values):
        return "boolean"

    # Numerical detection
    numeric_values = pd.to_numeric(
        values,
        errors="coerce"
    )

    if numeric_values.notna().mean() >= 0.8:
        return "numerical"

    # Categorical detection
    unique_count = values.nunique()
    total_count = len(values)

    if total_count > 0:
        unique_ratio = unique_count / total_count

        if unique_ratio <= 0.2:
            return "categorical"

    # Text detection
    return "text"


def detect_column_types(df):
    results = {}

    for column in df.columns:
        results[column] = detect_column_type(
            df[column]
        )

    return results
import pandas as pd

from app.type_detector import detect_column_types
from app.missing_analyzer import analyze_missing_values
from app.duplicate_analyzer import analyze_duplicates
from app.outlier_analyzer import analyze_outliers
from app.consistency_analyzer import analyze_formatting
from app.validity_analyzer import analyze_validity


def run_quality_analysis(df: pd.DataFrame):

    type_results = detect_column_types(df)

    missing_results = analyze_missing_values(df)

    duplicate_results = analyze_duplicates(df)

    outlier_results = analyze_outliers(df)

    consistency_results = analyze_formatting(df)

    validity_results = analyze_validity(df)

    return {
        "types": type_results,
        "missing": missing_results,
        "duplicates": duplicate_results,
        "outliers": outlier_results,
        "consistency": consistency_results,
        "validity": validity_results
    }
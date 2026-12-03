import pandas as pd


def analyze_missing_values(df):
    results = {}

    total_rows = len(df)

    for column in df.columns:
        missing_count = int(df[column].isnull().sum())

        if total_rows > 0:
            missing_percentage = round(
                (missing_count / total_rows) * 100,
                2
            )
        else:
            missing_percentage = 0

        if missing_count == 0:
            recommendation = "No action required"
        elif pd.api.types.is_numeric_dtype(df[column]):
            recommendation = "Consider median imputation"
        else:
            recommendation = "Consider mode imputation"

        results[column] = {
            "missing_count": missing_count,
            "missing_percentage": missing_percentage,
            "recommendation": recommendation
        }

    return results
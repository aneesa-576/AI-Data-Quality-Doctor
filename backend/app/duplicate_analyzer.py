import pandas as pd


def analyze_duplicates(df):
    duplicate_count = int(df.duplicated().sum())

    total_rows = len(df)

    if total_rows > 0:
        duplicate_percentage = round(
            (duplicate_count / total_rows) * 100,
            2
        )
    else:
        duplicate_percentage = 0

    if duplicate_count == 0:
        recommendation = "No duplicate rows found"
    else:
        recommendation = "Consider removing duplicate rows"

    return {
        "duplicate_count": duplicate_count,
        "duplicate_percentage": duplicate_percentage,
        "recommendation": recommendation
    }
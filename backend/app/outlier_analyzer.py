import pandas as pd


def analyze_outliers(df):
    results = {}

    numerical_columns = df.select_dtypes(
        include="number"
    ).columns

    for column in numerical_columns:

        values = df[column].dropna()

        if values.empty:
            continue

        Q1 = values.quantile(0.25)
        Q3 = values.quantile(0.75)

        IQR = Q3 - Q1

        lower_bound = Q1 - (1.5 * IQR)
        upper_bound = Q3 + (1.5 * IQR)

        outlier_mask = (
            (values < lower_bound) |
            (values > upper_bound)
        )

        outlier_count = int(
            outlier_mask.sum()
        )

        total_values = len(values)

        outlier_percentage = round(
            (outlier_count / total_values) * 100,
            2
        )

        if outlier_count == 0:

            recommendation = (
                "No potential outliers found"
            )

        else:

            recommendation = (
                "Review potential outliers using IQR method"
            )

        results[column] = {
            "outlier_count": outlier_count,
            "outlier_percentage": outlier_percentage,
            "total_values": total_values,
            "lower_bound": round(
                float(lower_bound),
                2
            ),
            "upper_bound": round(
                float(upper_bound),
                2
            ),
            "recommendation": recommendation
        }

    return results
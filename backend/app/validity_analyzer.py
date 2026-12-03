import pandas as pd
import re

from app.type_detector import detect_column_type


def is_valid_email(value):
    if pd.isna(value):
        return True

    pattern = r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$"

    return bool(
        re.match(
            pattern,
            str(value).strip()
        )
    )


def is_valid_phone(value):
    if pd.isna(value):
        return True

    value = str(value).strip()

    pattern = r"^\+?\d[\d\s-]{7,14}$"

    return bool(
        re.match(
            pattern,
            value
        )
    )


def is_standardized_numeric_age(series):
    """
    Detect whether an age column appears to contain
    standardized/scaled values rather than raw ages.

    Example standardized values:
        -2.7, -1.2, 0.08, 0.73, 1.8, 2.4

    Such values should NOT be checked using
    the raw age rule of 0-120.
    """

    numeric_values = pd.to_numeric(
        series.dropna(),
        errors="coerce"
    )

    numeric_values = numeric_values.dropna()

    if numeric_values.empty:
        return False

    minimum = numeric_values.min()
    maximum = numeric_values.max()

    # Negative values cannot represent raw age.
    # A small range around zero strongly suggests
    # standardized/normalized data.
    if minimum < 0 and maximum <= 10:
        return True

    if (
        minimum >= -5
        and maximum <= 5
        and numeric_values.abs().mean() < 2.5
    ):
        return True

    return False


def analyze_validity(df):

    results = {}

    for column in df.columns:

        values = df[column].dropna()

        if values.empty:
            continue

        detected_type = detect_column_type(
            df[column]
        )

        invalid_values = []

        rule = "General validity check"

        # ==================================================
        # EMAIL
        # ==================================================

        if detected_type == "email":

            rule = "Valid email format"

            for value in values:

                if not is_valid_email(value):
                    invalid_values.append(value)

        # ==================================================
        # PHONE
        # ==================================================

        elif detected_type == "phone":

            rule = "Valid phone number format"

            for value in values:

                if not is_valid_phone(value):
                    invalid_values.append(value)

        # ==================================================
        # AGE
        # ==================================================

        elif "age" in str(column).lower():

            if is_standardized_numeric_age(df[column]):

                # IMPORTANT:
                # Do not apply raw age 0-120 rule
                # to standardized/scaled values.

                rule = (
                    "Standardized numerical age values detected; "
                    "raw age range validation was not applied"
                )

            else:

                rule = (
                    "Age must be between 0 and 120"
                )

                numeric_values = pd.to_numeric(
                    values,
                    errors="coerce"
                )

                for original, number in zip(
                    values,
                    numeric_values
                ):

                    if (
                        pd.isna(number)
                        or number < 0
                        or number > 120
                    ):
                        invalid_values.append(
                            original
                        )

        # ==================================================
        # MARKS / SCORE / PERCENTAGE
        # ==================================================

        elif any(
            word in str(column).lower()
            for word in [
                "mark",
                "score",
                "percentage"
            ]
        ):

            rule = (
                "Value must be between 0 and 100"
            )

            numeric_values = pd.to_numeric(
                values,
                errors="coerce"
            )

            for original, number in zip(
                values,
                numeric_values
            ):

                if (
                    pd.isna(number)
                    or number < 0
                    or number > 100
                ):
                    invalid_values.append(
                        original
                    )

        # ==================================================
        # GENERAL NUMERICAL VALIDITY
        # ==================================================

        elif detected_type == "numerical":

            rule = (
                "Values should contain valid numeric data"
            )

            numeric_values = pd.to_numeric(
                values,
                errors="coerce"
            )

            for original, number in zip(
                values,
                numeric_values
            ):

                if pd.isna(number):
                    invalid_values.append(
                        original
                    )

        # ==================================================
        # RESULT
        # ==================================================

        total_values = len(values)

        invalid_count = len(
            invalid_values
        )

        invalid_percentage = round(
            (
                invalid_count /
                total_values
            ) * 100,
            2
        )

        recommendation = (
            "No invalid values detected"
            if invalid_count == 0
            else "Review or correct invalid values"
        )

        results[column] = {

            "detected_type":
                detected_type,

            "invalid_count":
                invalid_count,

            "invalid_percentage":
                invalid_percentage,

            "invalid_values":
                invalid_values,

            "rule":
                rule,

            "recommendation":
                recommendation
        }

    return results
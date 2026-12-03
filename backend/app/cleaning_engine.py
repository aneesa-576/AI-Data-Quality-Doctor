import pandas as pd

from app.validity_analyzer import (
    is_valid_email,
    is_valid_phone
)


def clean_dataset(df, recommendations):
    """
    Apply safe cleaning operations based on recommendations.

    The original DataFrame is never modified.

    Returns:
        {
            "cleaned_dataframe": cleaned_df,
            "cleaning_operations": [...]
        }
    """

    # Create a separate copy so the original dataset
    # remains unchanged.
    cleaned_df = df.copy()

    cleaning_operations = []

    # --------------------------------
    # Process Recommendations
    # --------------------------------

    for recommendation in recommendations:

        column = recommendation.get("column")
        action = recommendation.get(
            "recommended_action"
        )

        # --------------------------------
        # 1. Missing Numerical Values
        # --------------------------------

        if action == "median_imputation":

            if column not in cleaned_df.columns:
                continue

            missing_count = int(
                cleaned_df[column].isna().sum()
            )

            if missing_count == 0:
                continue

            numeric_values = pd.to_numeric(
                cleaned_df[column],
                errors="coerce"
            )

            median_value = numeric_values.median()

            if pd.isna(median_value):
                continue

            # Convert to float so decimal medians
            # such as 28.5 are safely supported.
            cleaned_df[column] = numeric_values.astype(
                float
            )

            cleaned_df[column] = (
                cleaned_df[column]
                .fillna(float(median_value))
            )

            cleaning_operations.append({
                "column": column,
                "operation": "median_imputation",
                "affected_values": missing_count,
                "replacement_value": float(
                    median_value
                )
            })

        # --------------------------------
        # 2. Missing Categorical Values
        # --------------------------------

        elif action == "mode_imputation":

            if column not in cleaned_df.columns:
                continue

            missing_count = int(
                cleaned_df[column].isna().sum()
            )

            if missing_count == 0:
                continue

            mode_values = (
                cleaned_df[column]
                .mode()
            )

            if mode_values.empty:
                continue

            mode_value = mode_values.iloc[0]

            cleaned_df[column] = (
                cleaned_df[column]
                .fillna(mode_value)
            )

            cleaning_operations.append({
                "column": column,
                "operation": "mode_imputation",
                "affected_values": missing_count,
                "replacement_value": str(
                    mode_value
                )
            })

        # --------------------------------
        # 3. Remove Exact Duplicates
        # --------------------------------

        elif action == "remove_duplicates":

            duplicate_count = int(
                cleaned_df.duplicated().sum()
            )

            if duplicate_count == 0:
                continue

            cleaned_df = (
                cleaned_df
                .drop_duplicates()
                .reset_index(drop=True)
            )

            cleaning_operations.append({
                "column": None,
                "operation": "remove_duplicates",
                "affected_rows": duplicate_count
            })

        # --------------------------------
        # 4. Invalid Numerical Values
        # --------------------------------

        elif action == "review_invalid_values":

            if column not in cleaned_df.columns:
                continue

            column_name = str(
                column
            ).lower()

            numeric_values = pd.to_numeric(
                cleaned_df[column],
                errors="coerce"
            )

            # ----------------------------
            # Age validation
            # ----------------------------

            if "age" in column_name:

                valid_mask = (
                    numeric_values.between(
                        0,
                        120
                    )
                )

            # ----------------------------
            # Marks / Score / Percentage
            # ----------------------------

            elif any(
                word in column_name
                for word in [
                    "mark",
                    "score",
                    "percentage"
                ]
            ):

                valid_mask = (
                    numeric_values.between(
                        0,
                        100
                    )
                )

            else:
                continue

            valid_values = numeric_values[
                valid_mask
            ]

            if valid_values.empty:
                continue

            median_value = valid_values.median()

            invalid_mask = (
                numeric_values.isna()
                | ~valid_mask
            )

            invalid_count = int(
                invalid_mask.sum()
            )

            if invalid_count == 0:
                continue

            # Convert to float BEFORE assigning
            # a potentially decimal median.
            cleaned_df[column] = (
                numeric_values.astype(float)
            )

            cleaned_df.loc[
                invalid_mask,
                column
            ] = float(median_value)

            cleaning_operations.append({
                "column": column,
                "operation": "invalid_value_replacement",
                "affected_values": invalid_count,
                "replacement_value": float(
                    median_value
                )
            })

        # --------------------------------
        # 5. Invalid Email / Phone Values
        # --------------------------------

        elif action == "validate_and_correct":

            if column not in cleaned_df.columns:
                continue

            detected_type = (
                recommendation.get(
                    "detected_type"
                )
            )

            # ----------------------------
            # Email
            # ----------------------------

            if detected_type == "email":

                invalid_mask = ~cleaned_df[
                    column
                ].apply(
                    is_valid_email
                )

            # ----------------------------
            # Phone
            # ----------------------------

            elif detected_type == "phone":

                invalid_mask = ~cleaned_df[
                    column
                ].apply(
                    is_valid_phone
                )

            else:
                continue

            invalid_count = int(
                invalid_mask.sum()
            )

            if invalid_count == 0:
                continue

            # We do NOT invent fake contact
            # information. Invalid values become
            # missing values for later review.
            cleaned_df.loc[
                invalid_mask,
                column
            ] = pd.NA

            cleaning_operations.append({
                "column": column,
                "operation": "invalid_to_missing",
                "affected_values": invalid_count,
                "detected_type": detected_type
            })

        # --------------------------------
        # 6. Standardize Formatting
        # --------------------------------

        elif action == "standardize_format":

            if column not in cleaned_df.columns:
                continue

            original_values = (
                cleaned_df[column].copy()
            )

            # Safe formatting operation:
            # remove leading/trailing spaces.
            cleaned_df[column] = (
                cleaned_df[column]
                .apply(
                    lambda value:
                    value.strip()
                    if isinstance(value, str)
                    else value
                )
            )

            changed_count = int(
                (
                    original_values.astype(str)
                    != cleaned_df[column].astype(str)
                ).sum()
            )

            if changed_count > 0:

                cleaning_operations.append({
                    "column": column,
                    "operation": "standardize_format",
                    "affected_values": changed_count
                })

        # --------------------------------
        # 7. Potential Outliers
        # --------------------------------

        elif action == "review_outliers":

            # Outliers are NOT automatically
            # modified because an outlier may
            # represent a legitimate observation.

            cleaning_operations.append({
                "column": column,
                "operation": "outlier_review_only",
                "affected_values": 0,
                "message": (
                    "Potential outliers were not "
                    "automatically modified"
                )
            })

    return {
        "cleaned_dataframe": cleaned_df,
        "cleaning_operations": cleaning_operations
    }
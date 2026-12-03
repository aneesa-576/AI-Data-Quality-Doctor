def generate_recommendations(analysis_results):

    recommendations = []

    types = analysis_results.get(
        "types",
        {}
    )

    # --------------------------------
    # Missing Value Recommendations
    # --------------------------------

    for column, result in analysis_results[
        "missing"
    ].items():

        missing_count = result[
            "missing_count"
        ]

        if missing_count > 0:

            detected_type = types.get(
                column,
                "unknown"
            )

            if detected_type == "numerical":

                action = "median_imputation"
                severity = "medium"
                reason = (
                    "Numerical column contains "
                    "missing values"
                )

            elif detected_type == "categorical":

                action = "mode_imputation"
                severity = "medium"
                reason = (
                    "Categorical column contains "
                    "missing values"
                )

            elif detected_type in [
                "email",
                "phone"
            ]:

                action = "review_missing_values"
                severity = "medium"
                reason = (
                    "Contact information should not "
                    "be blindly imputed"
                )

            else:

                action = "review_missing_values"
                severity = "medium"
                reason = (
                    "Column contains missing values"
                )

            recommendations.append({
                "column": column,
                "detected_type": detected_type,
                "issue": "missing_values",
                "severity": severity,
                "recommended_action": action,
                "reason": reason
            })

    # --------------------------------
    # Duplicate Recommendations
    # --------------------------------

    duplicate_result = (
        analysis_results["duplicates"]
    )

    if duplicate_result[
        "duplicate_count"
    ] > 0:

        recommendations.append({
            "column": None,
            "detected_type": None,
            "issue": "duplicates",
            "severity": "medium",
            "recommended_action":
                "remove_duplicates",
            "reason":
                "Exact duplicate rows were detected"
        })

    # --------------------------------
    # Outlier Recommendations
    # --------------------------------

    for column, result in analysis_results[
        "outliers"
    ].items():

        if result["outlier_count"] > 0:

            detected_type = types.get(
                column,
                "numerical"
            )

            recommendations.append({
                "column": column,
                "detected_type": detected_type,
                "issue": "potential_outliers",
                "severity": "medium",
                "recommended_action":
                    "review_outliers",
                "reason":
                    "Potential outliers were detected "
                    "using the IQR method"
            })

    # --------------------------------
    # Consistency Recommendations
    # --------------------------------

    for column, result in analysis_results[
        "consistency"
    ].items():

        if result["inconsistent"]:

            detected_type = types.get(
                column,
                "unknown"
            )

            recommendations.append({
                "column": column,
                "detected_type": detected_type,
                "issue": "consistency",
                "severity": "medium",
                "recommended_action":
                    "standardize_format",
                "reason":
                    "Formatting or pattern "
                    "inconsistency was detected"
            })

    # --------------------------------
    # Validity Recommendations
    # --------------------------------

    for column, result in analysis_results[
        "validity"
    ].items():

        if result["invalid_count"] > 0:

            detected_type = result[
                "detected_type"
            ]

            # Email
            if detected_type == "email":

                action = "validate_and_correct"

                reason = (
                    "Values do not match the "
                    "valid email format"
                )

            # Phone
            elif detected_type == "phone":

                action = "validate_and_correct"

                reason = (
                    "Values do not match the "
                    "valid phone number format"
                )

            # Age / Marks / Score / Percentage
            elif (
                "age" in str(column).lower()
                or "mark" in str(column).lower()
                or "score" in str(column).lower()
                or "percentage" in str(column).lower()
            ):

                action = "review_invalid_values"

                reason = result["rule"]

            # Other invalid numerical values
            else:

                action = "review_invalid_values"

                reason = result["rule"]

            recommendations.append({
                "column": column,
                "detected_type": detected_type,
                "issue": "invalid_values",
                "severity": "high",
                "recommended_action": action,
                "reason": reason
            })

    return recommendations
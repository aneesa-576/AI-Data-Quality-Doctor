from app.quality_scorer import (
    calculate_completeness_score,
    calculate_uniqueness_score,
    calculate_validity_score,
    calculate_consistency_score,
    calculate_statistical_integrity_score,
    calculate_overall_quality_score,
    get_quality_level
)

from app.profiler import profile_dataset


def create_quality_report(
    df,
    analysis_results,
    completeness_score,
    uniqueness_score,
    validity_score,
    consistency_score,
    statistical_integrity_score,
    overall_score,
    quality_level
):
    profile = profile_dataset(df)

    return {
        "dataset": {
            "rows": profile["rows"],
            "columns": profile["columns"],
            "column_names": profile["column_names"],
            "data_types": profile["data_types"],
            "missing_values": profile["missing_values"],
            "unique_values": profile["unique_values"],
            "duplicate_rows": profile["duplicate_rows"],
            "numerical_columns": profile["numerical_columns"],
            "categorical_columns": profile["categorical_columns"]
        },

        "quality": {
            "completeness": completeness_score,
            "uniqueness": uniqueness_score,
            "validity": validity_score,
            "consistency": consistency_score,
            "statistical_integrity": statistical_integrity_score,
            "overall_score": overall_score,
            "quality_level": quality_level
        },

        "issues": {
            "types": analysis_results["types"],
            "missing": analysis_results["missing"],
            "duplicates": analysis_results["duplicates"],
            "outliers": analysis_results["outliers"],
            "consistency": analysis_results["consistency"],
            "validity": analysis_results["validity"]
        }
    }


def calculate_quality_scores(analysis_results):

    # -----------------------------
    # Completeness
    # -----------------------------

    missing_percentages = [
        result["missing_percentage"]
        for result in analysis_results["missing"].values()
    ]

    if missing_percentages:
        missing_percentage = (
            sum(missing_percentages)
            / len(missing_percentages)
        )
    else:
        missing_percentage = 0

    # -----------------------------
    # Uniqueness
    # -----------------------------

    duplicate_percentage = (
        analysis_results["duplicates"]["duplicate_percentage"]
    )

    # -----------------------------
    # Validity
    # -----------------------------

    invalid_percentages = [
        result["invalid_percentage"]
        for result in analysis_results["validity"].values()
    ]

    if invalid_percentages:
        invalid_percentage = (
            sum(invalid_percentages)
            / len(invalid_percentages)
        )
    else:
        invalid_percentage = 0

    # -----------------------------
    # Consistency
    # -----------------------------

    consistency_issues = [
        result
        for result in analysis_results["consistency"].values()
        if result["inconsistent"]
    ]

    total_consistency_columns = (
        len(analysis_results["consistency"])
    )

    if total_consistency_columns > 0:
        consistency_issue_percentage = (
            len(consistency_issues)
            / total_consistency_columns
        ) * 100
    else:
        consistency_issue_percentage = 0

    # -----------------------------
    # Statistical Integrity
    # -----------------------------

    outlier_percentages = [
        result["outlier_percentage"]
        for result in analysis_results["outliers"].values()
    ]

    if outlier_percentages:
        statistical_integrity_percentage = (
            sum(outlier_percentages)
            / len(outlier_percentages)
        )
    else:
        statistical_integrity_percentage = 0

    # -----------------------------
    # Individual Scores
    # -----------------------------

    completeness_score = calculate_completeness_score(
        missing_percentage
    )

    uniqueness_score = calculate_uniqueness_score(
        duplicate_percentage
    )

    validity_score = calculate_validity_score(
        invalid_percentage
    )

    consistency_score = calculate_consistency_score(
        consistency_issue_percentage
    )

    statistical_integrity_score = (
        calculate_statistical_integrity_score(
            statistical_integrity_percentage
        )
    )

    # -----------------------------
    # Overall Score
    # -----------------------------

    overall_score = calculate_overall_quality_score(
        completeness_score,
        uniqueness_score,
        validity_score,
        consistency_score,
        statistical_integrity_score
    )

    # -----------------------------
    # Quality Level
    # -----------------------------

    quality_level = get_quality_level(
        overall_score
    )

    return {
        "completeness": completeness_score,
        "uniqueness": uniqueness_score,
        "validity": validity_score,
        "consistency": consistency_score,
        "statistical_integrity": statistical_integrity_score,
        "overall_score": overall_score,
        "quality_level": quality_level
    }
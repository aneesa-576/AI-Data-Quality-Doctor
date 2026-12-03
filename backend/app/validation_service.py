from app.quality_report import calculate_quality_scores


def validate_cleaning(before_analysis, after_analysis):

    before_scores = calculate_quality_scores(
        before_analysis
    )

    after_scores = calculate_quality_scores(
        after_analysis
    )

    quality_improvement = round(
        after_scores["overall_score"]
        - before_scores["overall_score"],
        2
    )

    # --------------------------------
    # DEFECT COUNTS
    # --------------------------------

    before_missing = sum(
        result["missing_count"]
        for result in before_analysis["missing"].values()
    )

    after_missing = sum(
        result["missing_count"]
        for result in after_analysis["missing"].values()
    )

    before_duplicates = (
        before_analysis["duplicates"]["duplicate_count"]
    )

    after_duplicates = (
        after_analysis["duplicates"]["duplicate_count"]
    )

    before_invalid = sum(
        result["invalid_count"]
        for result in before_analysis["validity"].values()
    )

    after_invalid = sum(
        result["invalid_count"]
        for result in after_analysis["validity"].values()
    )

    before_consistency = sum(
        1
        for result in before_analysis["consistency"].values()
        if result["inconsistent"]
    )

    after_consistency = sum(
        1
        for result in after_analysis["consistency"].values()
        if result["inconsistent"]
    )

    # --------------------------------
    # AUTOMATIC DEFECTS
    # --------------------------------

    automatic_defects_before = (
        before_duplicates
        + before_invalid
        + before_consistency
    )

    automatic_defects_after = (
        after_duplicates
        + after_invalid
        + after_consistency
    )

    # --------------------------------
    # VALIDATION STATUS
    # --------------------------------

    if automatic_defects_after > automatic_defects_before:

        status = "REVIEW"

    elif quality_improvement < 0:

        status = "REVIEW"

    elif (
        after_duplicates > 0
        or after_invalid > 0
        or after_consistency > 0
    ):

        status = "PASS_WITH_REVIEW"

    elif after_missing > 0:

        status = "PASS_WITH_REVIEW"

    else:

        status = "PASS"

    return {

        "status": status,

        "quality": {
            "before": before_scores["overall_score"],
            "after": after_scores["overall_score"],
            "improvement": quality_improvement
        },

        "defects": {

            "missing_values": {
                "before": before_missing,
                "after": after_missing
            },

            "duplicates": {
                "before": before_duplicates,
                "after": after_duplicates
            },

            "invalid_values": {
                "before": before_invalid,
                "after": after_invalid
            },

            "consistency_issues": {
                "before": before_consistency,
                "after": after_consistency
            }
        }
    }
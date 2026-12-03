def calculate_improvement(before, after):
    return round(after - before, 2)


def create_before_after_report(
    before_scores,
    after_scores,
    before_analysis,
    after_analysis
):
    """
    Create a structured comparison between
    dataset quality before and after cleaning.
    """

    report = {
        "quality_scores": {
            "before": before_scores,
            "after": after_scores,
            "overall_improvement": calculate_improvement(
                before_scores["overall_score"],
                after_scores["overall_score"]
            )
        },

        "defect_comparison": {
            "missing_values": {
                "before": sum(
                    result["missing_count"]
                    for result in before_analysis["missing"].values()
                ),
                "after": sum(
                    result["missing_count"]
                    for result in after_analysis["missing"].values()
                )
            },

            "duplicates": {
                "before": before_analysis["duplicates"]["duplicate_count"],
                "after": after_analysis["duplicates"]["duplicate_count"]
            },

            "invalid_values": {
                "before": sum(
                    result["invalid_count"]
                    for result in before_analysis["validity"].values()
                ),
                "after": sum(
                    result["invalid_count"]
                    for result in after_analysis["validity"].values()
                )
            },

            "consistency_issues": {
                "before": sum(
                    1
                    for result in before_analysis["consistency"].values()
                    if result["inconsistent"]
                ),
                "after": sum(
                    1
                    for result in after_analysis["consistency"].values()
                    if result["inconsistent"]
                )
            },

            "potential_outliers": {
                "before": sum(
                    result["outlier_count"]
                    for result in before_analysis["outliers"].values()
                ),
                "after": sum(
                    result["outlier_count"]
                    for result in after_analysis["outliers"].values()
                )
            }
        }
    }

    return report
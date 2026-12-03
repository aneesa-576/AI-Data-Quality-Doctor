def calculate_completeness_score(missing_percentage):
    score = 100 - missing_percentage
    score = max(0, min(100, score))
    return round(score, 2)


def calculate_uniqueness_score(duplicate_percentage):
    score = 100 - duplicate_percentage
    score = max(0, min(100, score))
    return round(score, 2)


def calculate_validity_score(invalid_percentage):
    score = 100 - invalid_percentage
    score = max(0, min(100, score))
    return round(score, 2)


def calculate_consistency_score(consistency_issue_percentage):
    score = 100 - consistency_issue_percentage
    score = max(0, min(100, score))
    return round(score, 2)
def calculate_overall_quality_score(
    completeness_score,
    uniqueness_score,
    validity_score,
    consistency_score,
    statistical_integrity_score
):
    """
    Calculate the overall dataset quality score.
    """

    score = (
        completeness_score * 0.25
        + uniqueness_score * 0.20
        + validity_score * 0.25
        + consistency_score * 0.20
        + statistical_integrity_score * 0.10
    )

    score = max(0, min(100, score))

    return round(score, 2)
def get_quality_level(overall_score):
    """
    Convert overall quality score into a quality level.
    """

    if overall_score >= 90:
        return "Excellent"

    if overall_score >= 75:
        return "Good"

    if overall_score >= 60:
        return "Fair"

    if overall_score >= 40:
        return "Poor"

    return "Critical"
def calculate_statistical_integrity_score(outlier_percentage):
    """
    Calculate statistical integrity score.

    100 = no potential outliers
    0 = all evaluated values are potential outliers
    """

    score = 100 - outlier_percentage

    score = max(0, min(100, score))

    return round(score, 2)
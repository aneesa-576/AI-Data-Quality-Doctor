import pandas as pd
import re

from app.type_detector import detect_column_type


# ============================================
# FORMAT PATTERN DETECTION
# ============================================

def detect_format_pattern(value):

    if pd.isna(value):
        return "missing"

    value = str(value)

    # Detect unnecessary surrounding whitespace
    if value != value.strip():
        return "whitespace"

    # ========================================
    # Email
    # ========================================

    if re.match(
        r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$",
        value
    ):
        return "email"

    # ========================================
    # Phone
    # ========================================

    if re.match(
        r"^\+?\d[\d\s-]{7,14}$",
        value
    ):
        return "phone"

    # ========================================
    # Date
    # ========================================

    if re.match(
        r"^\d{4}[-/]\d{1,2}[-/]\d{1,2}$",
        value
    ):
        return "date"

    # ========================================
    # Numeric
    # Supports:
    # 120
    # 120.5
    # -10.2
    # +10.2
    # 1.6278283330516029e-15
    # 1E-10
    # ========================================

    if re.match(
        r"^[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?$",
        value
    ):
        return "numeric"

    # ========================================
    # Alphabetic
    # ========================================

    if re.match(
        r"^[A-Za-z]+$",
        value
    ):
        return "alphabetic"

    # ========================================
    # Alphanumeric
    # ========================================

    if re.match(
        r"^[A-Za-z0-9]+$",
        value
    ):
        return "alphanumeric"

    # ========================================
    # Text containing spaces
    # ========================================

    if re.match(
        r"^[A-Za-z ]+$",
        value
    ):
        return "text_with_spaces"

    # ========================================
    # Unknown / Other
    # ========================================

    return "other"


# ============================================
# COLUMN FORMAT ANALYSIS
# ============================================

def analyze_formatting(df):

    results = {}

    for column in df.columns:

        values = df[column].dropna()

        if values.empty:
            continue

        # Detect the overall column type
        detected_type = detect_column_type(
            df[column]
        )

        patterns = {}

        # Detect the format of every value
        for value in values:

            pattern = detect_format_pattern(
                value
            )

            patterns[pattern] = (
                patterns.get(pattern, 0) + 1
            )

        # ====================================
        # Ignore missing values
        # ====================================

        non_missing_patterns = {
            key: value
            for key, value in patterns.items()
            if key != "missing"
        }

        # ====================================
        # Determine consistency
        # ====================================

        inconsistent = (
            len(non_missing_patterns) > 1
        )

        # Whitespace is always considered
        # a formatting issue.
        if "whitespace" in non_missing_patterns:
            inconsistent = True

        # ====================================
        # Recommendation
        # ====================================

        if inconsistent:

            recommendation = (
                "Standardize formatting patterns"
            )

        else:

            recommendation = (
                "No formatting issue detected"
            )

        # ====================================
        # Store result
        # ====================================

        results[column] = {

            "detected_type":
                detected_type,

            "patterns":
                patterns,

            "inconsistent":
                inconsistent,

            "recommendation":
                recommendation
        }

    return results
from pathlib import Path

import pandas as pd
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.ml_engine import (
    evaluate_classification,
    evaluate_classification_cv
)


router = APIRouter(
    prefix="/ml",
    tags=["Machine Learning"]
)


BASE_DIR = Path(__file__).resolve().parent.parent.parent

UPLOAD_DIR = BASE_DIR / "storage" / "uploads"

CLEANED_DIR = BASE_DIR / "storage" / "cleaned"


class MLComparisonRequest(BaseModel):
    target_column: str


def load_original_dataset(dataset_id: str):

    csv_path = UPLOAD_DIR / f"{dataset_id}.csv"
    xlsx_path = UPLOAD_DIR / f"{dataset_id}.xlsx"

    if csv_path.exists():
        file_path = csv_path

    elif xlsx_path.exists():
        file_path = xlsx_path

    else:
        raise HTTPException(
            status_code=404,
            detail="Original dataset not found"
        )

    try:

        if file_path.suffix.lower() == ".csv":
            return pd.read_csv(file_path)

        return pd.read_excel(file_path)

    except Exception as e:

        raise HTTPException(
            status_code=400,
            detail=f"Unable to read original dataset: {str(e)}"
        )


def load_cleaned_dataset(dataset_id: str):

    csv_path = (
        CLEANED_DIR /
        f"{dataset_id}_cleaned.csv"
    )

    xlsx_path = (
        CLEANED_DIR /
        f"{dataset_id}_cleaned.xlsx"
    )

    if csv_path.exists():
        file_path = csv_path

    elif xlsx_path.exists():
        file_path = xlsx_path

    else:
        raise HTTPException(
            status_code=404,
            detail=(
                "Cleaned dataset not found. "
                "Run cleaning before comparing ML performance."
            )
        )

    try:

        if file_path.suffix.lower() == ".csv":
            return pd.read_csv(file_path)

        return pd.read_excel(file_path)

    except Exception as e:

        raise HTTPException(
            status_code=400,
            detail=f"Unable to read cleaned dataset: {str(e)}"
        )


def validate_target(
    df: pd.DataFrame,
    target_column: str,
    dataset_name: str
):

    if target_column not in df.columns:

        raise HTTPException(
            status_code=400,
            detail={
                "message": (
                    f"Target column '{target_column}' "
                    f"does not exist in the "
                    f"{dataset_name} dataset"
                ),
                "available_columns":
                    df.columns.tolist()
            }
        )

    target_values = df[target_column].dropna()

    if target_values.empty:

        raise HTTPException(
            status_code=400,
            detail=(
                f"Target column contains no usable values "
                f"in the {dataset_name} dataset"
            )
        )

    if target_values.nunique() < 2:

        raise HTTPException(
            status_code=400,
            detail=(
                f"Target column must contain at least "
                f"two classes in the {dataset_name} dataset"
            )
        )


def calculate_metric_improvement(
    before,
    after
):

    metrics = [
        "accuracy",
        "precision",
        "recall",
        "f1_score"
    ]

    result = {}

    for metric in metrics:

        before_value = float(
            before.get(metric, 0)
        )

        after_value = float(
            after.get(metric, 0)
        )

        result[metric] = round(
            after_value - before_value,
            4
        )

    return result


@router.post("/compare/{dataset_id}")
def compare_ml_performance(
    dataset_id: str,
    request: MLComparisonRequest
):

    target_column = request.target_column

    original_df = load_original_dataset(
        dataset_id
    )

    cleaned_df = load_cleaned_dataset(
        dataset_id
    )

    validate_target(
        original_df,
        target_column,
        "original"
    )

    validate_target(
        cleaned_df,
        target_column,
        "cleaned"
    )

    try:

        before_metrics = evaluate_classification(
            original_df,
            target_column
        )

        after_metrics = evaluate_classification(
            cleaned_df,
            target_column
        )

        before_cv = evaluate_classification_cv(
            original_df,
            target_column
        )

        after_cv = evaluate_classification_cv(
            cleaned_df,
            target_column
        )

    except Exception as e:

        raise HTTPException(
            status_code=400,
            detail={
                "message":
                    "ML comparison evaluation failed",
                "error":
                    str(e)
            }
        )

    test_split_improvement = (
        calculate_metric_improvement(
            before_metrics,
            after_metrics
        )
    )

    cv_improvement = (
        calculate_metric_improvement(
            before_cv,
            after_cv
        )
    )

    return {

        "status": "success",

        "message": (
            "Before and after ML evaluation "
            "completed successfully"
        ),

        "dataset_id":
            dataset_id,

        "target_column":
            target_column,

        "evaluation_method": {
            "model":
                "Random Forest Classifier",

            "cross_validation":
                "Stratified 5-Fold Cross-Validation",

            "random_state":
                42
        },

        "before": {

            "dataset":
                "original",

            "rows":
                int(original_df.shape[0]),

            "columns":
                int(original_df.shape[1]),

            "features":
                int(original_df.shape[1] - 1),

            "test_split_metrics":
                before_metrics,

            "cross_validation_metrics":
                before_cv
        },

        "after": {

            "dataset":
                "cleaned",

            "rows":
                int(cleaned_df.shape[0]),

            "columns":
                int(cleaned_df.shape[1]),

            "features":
                int(cleaned_df.shape[1] - 1),

            "test_split_metrics":
                after_metrics,

            "cross_validation_metrics":
                after_cv
        },

        "improvement": {

            "test_split":
                test_split_improvement,

            "cross_validation":
                cv_improvement
        }
    }
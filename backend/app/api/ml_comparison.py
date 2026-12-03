import pandas as pd
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.file_service import load_dataset_df
from app.ml_engine import (
    detect_task_type,
    evaluate_model,
    evaluate_model_cv
)


router = APIRouter(
    prefix="/ml",
    tags=["Machine Learning"]
)


class MLComparisonRequest(BaseModel):
    target_column: str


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
                f"two distinct values in the {dataset_name} dataset"
            )
        )


def calculate_metric_improvement(
    before,
    after,
    task_type: str = "classification"
):

    metrics = (
        ["r2_score", "rmse", "mae"]
        if task_type == "regression"
        else ["accuracy", "precision", "recall", "f1_score"]
    )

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

    original_df, _ = load_dataset_df(
        dataset_id,
        use_cleaned=False
    )

    cleaned_df, _ = load_dataset_df(
        dataset_id,
        use_cleaned=True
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

    task_type = detect_task_type(cleaned_df[target_column].dropna())

    try:

        before_metrics = evaluate_model(
            original_df,
            target_column,
            task_type=task_type
        )

        after_metrics = evaluate_model(
            cleaned_df,
            target_column,
            task_type=task_type
        )

        before_cv = evaluate_model_cv(
            original_df,
            target_column,
            task_type=task_type
        )

        after_cv = evaluate_model_cv(
            cleaned_df,
            target_column,
            task_type=task_type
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
            after_metrics,
            task_type=task_type
        )
    )

    cv_improvement = (
        calculate_metric_improvement(
            before_cv,
            after_cv,
            task_type=task_type
        )
    )

    model_label = (
        "Random Forest Regressor"
        if task_type == "regression"
        else "Random Forest Classifier"
    )
    cv_label = (
        "5-Fold Cross-Validation"
        if task_type == "regression"
        else "Stratified 5-Fold Cross-Validation"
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

        "task_type":
            task_type,

        "evaluation_method": {
            "model":
                model_label,

            "cross_validation":
                cv_label,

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
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.file_service import load_dataset_df
from app.ml_engine import evaluate_model


router = APIRouter(
    prefix="/ml",
    tags=["Machine Learning"]
)


class MLEvaluationRequest(BaseModel):

    target_column: str

    use_cleaned_dataset: bool = True


@router.post("/{dataset_id}")
def evaluate_ml(
    dataset_id: str,
    request: MLEvaluationRequest
):

    # --------------------------------
    # LOAD DATASET
    # --------------------------------

    df, _ = load_dataset_df(
        dataset_id,
        use_cleaned=request.use_cleaned_dataset
    )


    # --------------------------------
    # VALIDATE TARGET
    # --------------------------------

    target_column = request.target_column

    if target_column not in df.columns:

        raise HTTPException(
            status_code=400,
            detail={
                "message": (
                    f"Target column "
                    f"'{target_column}' "
                    "does not exist"
                ),
                "available_columns":
                    df.columns.tolist()
            }
        )


    # --------------------------------
    # CHECK TARGET DATA
    # --------------------------------

    target_values = df[target_column].dropna()

    if target_values.empty:

        raise HTTPException(
            status_code=400,
            detail=(
                "Target column contains "
                "no usable values"
            )
        )


    if target_values.nunique() < 2:

        raise HTTPException(
            status_code=400,
            detail=(
                "Target column must contain "
                "at least two distinct values for "
                "ML evaluation"
            )
        )


    # --------------------------------
    # PREPARE FEATURES
    # --------------------------------

    feature_columns = [
        column
        for column in df.columns
        if column != target_column
    ]


    if not feature_columns:

        raise HTTPException(
            status_code=400,
            detail=(
                "No feature columns available "
                "after selecting the target"
            )
        )


    # --------------------------------
    # RUN ML EVALUATION
    # --------------------------------

    try:

        metrics = evaluate_model(
            df,
            target_column
        )

    except Exception as e:

        raise HTTPException(
            status_code=400,
            detail={
                "message": "ML evaluation failed",
                "error": str(e)
            }
        )


    # --------------------------------
    # RESPONSE
    # --------------------------------

    return {

        "status": "success",

        "message": (
            "ML evaluation completed successfully"
        ),

        "dataset_id": dataset_id,

        "dataset": {

            "rows": int(df.shape[0]),

            "columns": int(df.shape[1]),

            "target_column":
                target_column,

            "feature_columns":
                feature_columns
        },

        "evaluation": metrics
    }
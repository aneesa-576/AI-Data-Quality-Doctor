from pathlib import Path
from typing import Optional

import pandas as pd
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.ml_engine import evaluate_classification


router = APIRouter(
    prefix="/ml",
    tags=["Machine Learning"]
)


BASE_DIR = Path(__file__).resolve().parent.parent.parent

UPLOAD_DIR = BASE_DIR / "storage" / "uploads"

CLEANED_DIR = BASE_DIR / "storage" / "cleaned"


class MLEvaluationRequest(BaseModel):

    target_column: str

    use_cleaned_dataset: bool = True


def load_dataset(
    dataset_id: str,
    use_cleaned_dataset: bool
):

    if use_cleaned_dataset:

        csv_path = (
            CLEANED_DIR
            / f"{dataset_id}_cleaned.csv"
        )

        xlsx_path = (
            CLEANED_DIR
            / f"{dataset_id}_cleaned.xlsx"
        )

        if csv_path.exists():

            file_path = csv_path
            file_type = "csv"

        elif xlsx_path.exists():

            file_path = xlsx_path
            file_type = "xlsx"

        else:

            raise HTTPException(
                status_code=404,
                detail=(
                    "Cleaned dataset not found. "
                    "Run the cleaning process first."
                )
            )

    else:

        csv_path = (
            UPLOAD_DIR
            / f"{dataset_id}.csv"
        )

        xlsx_path = (
            UPLOAD_DIR
            / f"{dataset_id}.xlsx"
        )

        if csv_path.exists():

            file_path = csv_path
            file_type = "csv"

        elif xlsx_path.exists():

            file_path = xlsx_path
            file_type = "xlsx"

        else:

            raise HTTPException(
                status_code=404,
                detail="Original dataset not found"
            )

    try:

        if file_type == "csv":

            df = pd.read_csv(file_path)

        else:

            df = pd.read_excel(file_path)

    except Exception as e:

        raise HTTPException(
            status_code=400,
            detail=(
                f"Unable to read dataset: {str(e)}"
            )
        )

    return df


@router.post("/{dataset_id}")
def evaluate_ml(
    dataset_id: str,
    request: MLEvaluationRequest
):

    # --------------------------------
    # LOAD DATASET
    # --------------------------------

    df = load_dataset(
        dataset_id,
        request.use_cleaned_dataset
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
                "at least two classes for "
                "classification"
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

        metrics = evaluate_classification(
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
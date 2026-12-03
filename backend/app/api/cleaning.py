from pathlib import Path
from typing import List, Optional

import pandas as pd
from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel

from app.diagnosis_service import run_quality_analysis
from app.recommendation_engine import generate_recommendations
from app.cleaning_engine import clean_dataset
from app.before_after_service import create_before_after_report
from app.cleaned_file_service import save_cleaned_dataset
from app.validation_service import validate_cleaning
from app.quality_report import calculate_quality_scores


router = APIRouter(
    prefix="/cleaning",
    tags=["Dataset Cleaning"]
)


BASE_DIR = Path(__file__).resolve().parent.parent.parent

UPLOAD_DIR = BASE_DIR / "storage" / "uploads"


class CleaningRequest(BaseModel):

    remove_columns: List[str] = []

    target_column: Optional[str] = None


def load_dataset(dataset_id: str):

    csv_path = UPLOAD_DIR / f"{dataset_id}.csv"

    xlsx_path = UPLOAD_DIR / f"{dataset_id}.xlsx"

    if csv_path.exists():

        file_path = csv_path

        file_type = "csv"

    elif xlsx_path.exists():

        file_path = xlsx_path

        file_type = "xlsx"

    else:

        raise HTTPException(
            status_code=404,
            detail="Dataset not found"
        )

    try:

        if file_type == "csv":

            df = pd.read_csv(file_path)

        else:

            df = pd.read_excel(file_path)

    except Exception as e:

        raise HTTPException(
            status_code=400,
            detail=f"Unable to read dataset: {str(e)}"
        )

    return df, file_type


@router.post("/{dataset_id}")
def clean_dataset_api(
    dataset_id: str,
    request: CleaningRequest
):

    # --------------------------------
    # LOAD DATASET
    # --------------------------------

    df, file_type = load_dataset(dataset_id)

    original_columns = df.columns.tolist()


    # --------------------------------
    # VALIDATE TARGET COLUMN
    # --------------------------------

    if request.target_column:

        if request.target_column not in original_columns:

            raise HTTPException(
                status_code=400,
                detail=(
                    f"Target column "
                    f"'{request.target_column}' "
                    f"does not exist in dataset"
                )
            )


    # --------------------------------
    # VALIDATE REMOVE COLUMNS
    # --------------------------------

    invalid_columns = [
        column
        for column in request.remove_columns
        if column not in original_columns
    ]

    if invalid_columns:

        raise HTTPException(
            status_code=400,
            detail={
                "message": "Some selected columns do not exist",
                "invalid_columns": invalid_columns
            }
        )


    # --------------------------------
    # PROTECT TARGET COLUMN
    # --------------------------------

    if (
        request.target_column
        and request.target_column
        in request.remove_columns
    ):

        raise HTTPException(
            status_code=400,
            detail=(
                f"Target column "
                f"'{request.target_column}' "
                f"cannot be removed"
            )
        )


    # --------------------------------
    # BEFORE ANALYSIS
    # --------------------------------

    before_analysis = run_quality_analysis(df)

    before_scores = calculate_quality_scores(
        before_analysis
    )

    recommendations = generate_recommendations(
        before_analysis
    )


    # --------------------------------
    # CLEAN DATASET
    # --------------------------------

    cleaning_result = clean_dataset(
        df,
        recommendations
    )

    cleaned_df = (
        cleaning_result["cleaned_dataframe"]
    )

    cleaning_operations = (
        cleaning_result["cleaning_operations"]
    )


    # --------------------------------
    # FINAL DUPLICATE CHECK
    # --------------------------------
    #
    # Some cleaning operations can create
    # new exact duplicate rows.
    #
    # Therefore, perform one final duplicate
    # check after ALL automatic cleaning.
    # --------------------------------

    final_duplicate_count = int(
        cleaned_df.duplicated().sum()
    )

    if final_duplicate_count > 0:

        cleaned_df = (
            cleaned_df
            .drop_duplicates()
            .reset_index(drop=True)
        )

        cleaning_operations.append({
            "column": None,
            "operation": "remove_duplicates_after_cleaning",
            "affected_rows": final_duplicate_count
        })


    # --------------------------------
    # REMOVE USER-SELECTED COLUMNS
    # --------------------------------

    removed_columns = []

    if request.remove_columns:

        cleaned_df = cleaned_df.drop(
            columns=request.remove_columns
        )

        removed_columns = (
            request.remove_columns.copy()
        )

        cleaning_operations.append({
            "operation": "remove_columns",
            "columns": removed_columns,
            "count": len(removed_columns)
        })


    # --------------------------------
    # AFTER ANALYSIS
    # --------------------------------

    after_analysis = run_quality_analysis(
        cleaned_df
    )

    after_scores = calculate_quality_scores(
        after_analysis
    )


    # --------------------------------
    # BEFORE / AFTER REPORT
    # --------------------------------

    before_after_report = (
        create_before_after_report(
            before_scores,
            after_scores,
            before_analysis,
            after_analysis
        )
    )


    # --------------------------------
    # VALIDATION
    # --------------------------------

    validation = validate_cleaning(
        before_analysis,
        after_analysis
    )


    # --------------------------------
    # SAVE CLEANED DATASET
    # --------------------------------

    try:

        cleaned_file_path = save_cleaned_dataset(
            cleaned_df,
            dataset_id,
            file_type
        )

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=(
                "Unable to save cleaned dataset: "
                f"{str(e)}"
            )
        )


    # --------------------------------
    # RESPONSE
    # --------------------------------

    return {

        "status": "success",

        "message": (
            "Dataset cleaned and validated successfully"
        ),

        "dataset_id": dataset_id,

        "original_dataset": {

            "rows": int(df.shape[0]),

            "columns": int(df.shape[1])
        },

        "cleaned_dataset": {

            "rows": int(
                cleaned_df.shape[0]
            ),

            "columns": int(
                cleaned_df.shape[1]
            ),

            "column_names":
                cleaned_df.columns.tolist()
        },

        "recommendations":
            recommendations,

        "cleaning_operations":
            cleaning_operations,

        "removed_columns":
            removed_columns,

        "target_column":
            request.target_column,

        "before_after":
            before_after_report,

        "validation":
            validation,

        "cleaned_file": {

            "filename":
                cleaned_file_path.name,

            "file_type":
                file_type,

            "download_url":
                f"/cleaning/download/{dataset_id}"
        }
    }


@router.get("/download/{dataset_id}")
def download_cleaned_dataset(
    dataset_id: str
):

    csv_path = (
        BASE_DIR
        / "storage"
        / "cleaned"
        / f"{dataset_id}_cleaned.csv"
    )

    xlsx_path = (
        BASE_DIR
        / "storage"
        / "cleaned"
        / f"{dataset_id}_cleaned.xlsx"
    )


    if csv_path.exists():

        return FileResponse(
            path=csv_path,
            filename=csv_path.name,
            media_type="text/csv"
        )


    if xlsx_path.exists():

        return FileResponse(
            path=xlsx_path,
            filename=xlsx_path.name,
            media_type=(
                "application/"
                "vnd.openxmlformats-officedocument."
                "spreadsheetml.sheet"
            )
        )


    raise HTTPException(
        status_code=404,
        detail="Cleaned dataset not found"
    )
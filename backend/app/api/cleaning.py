from typing import List, Optional

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel

from app.diagnosis_service import run_quality_analysis
from app.recommendation_engine import generate_recommendations
from app.cleaning_engine import clean_dataset
from app.before_after_service import create_before_after_report
from app.cleaned_file_service import save_cleaned_dataset
from app.file_service import load_dataset_df, resolve_dataset_path
from app.validation_service import validate_cleaning
from app.quality_report import calculate_quality_scores


router = APIRouter(
    prefix="/cleaning",
    tags=["Dataset Cleaning"]
)


class CleaningRequest(BaseModel):

    remove_columns: List[str] = []

    target_column: Optional[str] = None


@router.post("/{dataset_id}")
def clean_dataset_api(
    dataset_id: str,
    request: CleaningRequest
):

    # --------------------------------
    # LOAD DATASET
    # --------------------------------

    df, file_type = load_dataset_df(dataset_id, use_cleaned=False)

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
    file_path, file_type = resolve_dataset_path(dataset_id, use_cleaned=True)

    if file_type == "csv":
        return FileResponse(
            path=file_path,
            filename=file_path.name,
            media_type="text/csv"
        )

    return FileResponse(
        path=file_path,
        filename=file_path.name,
        media_type=(
            "application/"
            "vnd.openxmlformats-officedocument."
            "spreadsheetml.sheet"
        )
    )
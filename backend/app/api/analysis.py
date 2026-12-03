from fastapi import APIRouter, HTTPException
from pathlib import Path
import pandas as pd

from app.diagnosis_service import run_quality_analysis
from app.quality_report import (
    calculate_quality_scores,
    create_quality_report
)


router = APIRouter(
    prefix="/analysis",
    tags=["Quality Analysis"]
)


BASE_DIR = Path(__file__).resolve().parent.parent.parent
UPLOAD_DIR = BASE_DIR / "storage" / "uploads"


@router.get("/{dataset_id}")
def analyze_dataset(dataset_id: str):

    csv_path = UPLOAD_DIR / f"{dataset_id}.csv"
    xlsx_path = UPLOAD_DIR / f"{dataset_id}.xlsx"

    if csv_path.exists():
        file_path = csv_path

    elif xlsx_path.exists():
        file_path = xlsx_path

    else:
        raise HTTPException(
            status_code=404,
            detail="Dataset not found"
        )

    try:
        if file_path.suffix.lower() == ".csv":
            df = pd.read_csv(file_path)
        else:
            df = pd.read_excel(file_path)

    except Exception as e:
        raise HTTPException(
            status_code=400,
            detail=f"Unable to read dataset: {str(e)}"
        )

    analysis_results = run_quality_analysis(df)

    scores = calculate_quality_scores(
        analysis_results
    )

    report = create_quality_report(
        df,
        analysis_results,
        scores["completeness"],
        scores["uniqueness"],
        scores["validity"],
        scores["consistency"],
        scores["statistical_integrity"],
        scores["overall_score"],
        scores["quality_level"]
    )

    return {
        "status": "success",
        "dataset_id": dataset_id,
        "report": report
    }
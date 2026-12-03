from fastapi import APIRouter

from app.diagnosis_service import run_quality_analysis
from app.file_service import load_dataset_df
from app.quality_report import (
    calculate_quality_scores,
    create_quality_report
)


router = APIRouter(
    prefix="/analysis",
    tags=["Quality Analysis"]
)


@router.get("/{dataset_id}")
def analyze_dataset(dataset_id: str):
    df, _ = load_dataset_df(dataset_id, use_cleaned=False)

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
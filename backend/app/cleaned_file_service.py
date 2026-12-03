from pathlib import Path

import pandas as pd


BASE_DIR = Path(__file__).resolve().parent.parent

CLEANED_DIR = (
    BASE_DIR
    / "storage"
    / "cleaned"
)


def create_cleaned_directory():
    CLEANED_DIR.mkdir(
        parents=True,
        exist_ok=True
    )


def save_cleaned_dataset(
    df: pd.DataFrame,
    dataset_id: str,
    file_type: str = "csv"
) -> Path:

    create_cleaned_directory()

    file_type = file_type.lower()

    if file_type == "csv":

        file_path = (
            CLEANED_DIR
            / f"{dataset_id}_cleaned.csv"
        )

        df.to_csv(
            file_path,
            index=False
        )

    elif file_type == "xlsx":

        file_path = (
            CLEANED_DIR
            / f"{dataset_id}_cleaned.xlsx"
        )

        df.to_excel(
            file_path,
            index=False
        )

    else:

        raise ValueError(
            "Unsupported file type. "
            "Use CSV or XLSX."
        )

    return file_path
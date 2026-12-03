from pathlib import Path
from uuid import UUID, uuid4
import shutil

import pandas as pd
from fastapi import HTTPException

BASE_DIR = Path(__file__).resolve().parent.parent

UPLOAD_DIR = BASE_DIR / "storage" / "uploads"
CLEANED_DIR = BASE_DIR / "storage" / "cleaned"

ALLOWED_EXTENSIONS = {".csv", ".xlsx"}

MAX_FILE_SIZE = 50 * 1024 * 1024  # 50 MB


def get_file_extension(filename: str) -> str:
    return Path(filename).suffix.lower()


def is_allowed_file(filename: str) -> bool:
    extension = get_file_extension(filename)
    return extension in ALLOWED_EXTENSIONS


def generate_dataset_id() -> str:
    return str(uuid4())


def validate_dataset_id(dataset_id: str) -> str:
    """Validate that dataset_id is a canonical UUID string to prevent path traversal."""
    try:
        return str(UUID(dataset_id))
    except (ValueError, TypeError):
        raise HTTPException(
            status_code=400,
            detail="Invalid dataset ID format"
        )


def create_upload_directory():
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


def save_uploaded_file(file, dataset_id: str) -> Path:
    create_upload_directory()

    extension = get_file_extension(file.filename)

    safe_filename = f"{dataset_id}{extension}"

    file_path = UPLOAD_DIR / safe_filename

    with file_path.open("wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    return file_path


def resolve_dataset_path(dataset_id: str, use_cleaned: bool = False) -> tuple[Path, str]:
    """Resolve and validate the stored CSV or XLSX path for an original or cleaned dataset."""
    safe_id = validate_dataset_id(dataset_id)

    if use_cleaned:
        directory = CLEANED_DIR
        suffix_stem = f"{safe_id}_cleaned"
        not_found_detail = "Cleaned dataset not found. Run the cleaning process first."
    else:
        directory = UPLOAD_DIR
        suffix_stem = safe_id
        not_found_detail = "Dataset not found"

    csv_path = directory / f"{suffix_stem}.csv"
    xlsx_path = directory / f"{suffix_stem}.xlsx"

    if csv_path.exists():
        return csv_path, "csv"
    if xlsx_path.exists():
        return xlsx_path, "xlsx"

    raise HTTPException(status_code=404, detail=not_found_detail)


def load_dataset_df(dataset_id: str, use_cleaned: bool = False) -> tuple[pd.DataFrame, str]:
    """Load an uploaded or cleaned dataset as a pandas DataFrame along with its file type."""
    file_path, file_type = resolve_dataset_path(dataset_id, use_cleaned=use_cleaned)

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
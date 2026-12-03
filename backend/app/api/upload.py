from fastapi import APIRouter, UploadFile, File, HTTPException
from pathlib import Path
import pandas as pd

from app.file_service import (
    is_allowed_file,
    generate_dataset_id,
    save_uploaded_file,
    MAX_FILE_SIZE
)


router = APIRouter(
    prefix="/upload",
    tags=["Dataset Upload"]
)


@router.post("/")
async def upload_dataset(file: UploadFile = File(...)):

    # 1. Check filename
    if not file.filename:
        raise HTTPException(
            status_code=400,
            detail="No file selected"
        )

    # 2. Check file extension
    if not is_allowed_file(file.filename):
        raise HTTPException(
            status_code=400,
            detail="Only CSV and XLSX files are supported"
        )

    # 3. Read file contents
    contents = await file.read()

    # 4. Check file size
    if len(contents) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="File size exceeds the 50 MB limit"
        )

    # 5. Generate unique dataset ID
    dataset_id = generate_dataset_id()

    # 6. Reset file position
    await file.seek(0)

    # 7. Save original file
    file_path = save_uploaded_file(
        file,
        dataset_id
    )

    # 8. Check that the dataset can actually be read
    try:

        if file_path.suffix.lower() == ".csv":
            df = pd.read_csv(file_path)

        else:
            df = pd.read_excel(file_path)

    except Exception as e:

        file_path.unlink(missing_ok=True)

        raise HTTPException(
            status_code=400,
            detail=f"Unable to read dataset: {str(e)}"
        )

    # 9. Return upload information
    return {
        "status": "success",
        "message": "Dataset uploaded successfully",
        "dataset_id": dataset_id,
        "filename": file.filename,
        "file_type": file_path.suffix.lower().replace(".", ""),
        "rows": int(df.shape[0]),
        "columns": int(df.shape[1])
    }
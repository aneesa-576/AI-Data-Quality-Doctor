from pathlib import Path
from uuid import uuid4
import shutil

BASE_DIR = Path(__file__).resolve().parent.parent

UPLOAD_DIR = BASE_DIR / "storage" / "uploads"

ALLOWED_EXTENSIONS = {".csv", ".xlsx"}

MAX_FILE_SIZE = 50 * 1024 * 1024  # 50 MB


def get_file_extension(filename: str) -> str:
    return Path(filename).suffix.lower()


def is_allowed_file(filename: str) -> bool:
    extension = get_file_extension(filename)
    return extension in ALLOWED_EXTENSIONS


def generate_dataset_id() -> str:
    return str(uuid4())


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
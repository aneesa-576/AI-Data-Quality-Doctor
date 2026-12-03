import io
from fastapi.testclient import TestClient
import pytest

from app import cleaned_file_service, file_service
from app.main import app


@pytest.fixture(autouse=True)
def isolated_storage(tmp_path, monkeypatch):
    uploads = tmp_path / "uploads"
    cleaned = tmp_path / "cleaned"
    uploads.mkdir(parents=True, exist_ok=True)
    cleaned.mkdir(parents=True, exist_ok=True)

    monkeypatch.setattr(file_service, "UPLOAD_DIR", uploads)
    monkeypatch.setattr(file_service, "CLEANED_DIR", cleaned)
    monkeypatch.setattr(cleaned_file_service, "CLEANED_DIR", cleaned)


client = TestClient(app)


def test_root_health():
    res = client.get("/")
    assert res.status_code == 200
    assert res.json()["message"] == "AI Data Quality Doctor Backend is running"


def test_rejects_invalid_file_type_and_bad_dataset_id():
    res = client.post(
        "/upload/",
        files={"file": ("notes.txt", b"hello", "text/plain")},
    )
    assert res.status_code == 400

    bad_id = client.get("/analysis/not-a-valid-uuid")
    assert bad_id.status_code == 400


def test_full_classification_pipeline_with_nan_target_and_multiword_text():
    rows = ["Age,Marks,City,Email,Target"]
    cities = ["London", "New York", "San Francisco", "Paris"]
    for i in range(24):
        age = -5 if i == 0 else (20 + (i % 15))
        marks = "" if i == 1 else str(60 + (i % 35))
        city = f"  {cities[i % 4]}  " if i == 2 else cities[i % 4]
        email = "bad-email" if i == 3 else f"user{i}@example.com"
        target = "" if i == 4 else ("Pass" if i % 2 == 0 else "Fail")
        rows.append(f"{age},{marks},{city},{email},{target}")
    # Add an exact duplicate row
    rows.append(rows[-1])
    csv_bytes = "\n".join(rows).encode("utf-8")

    upload_res = client.post(
        "/upload/",
        files={"file": ("students.csv", io.BytesIO(csv_bytes), "text/csv")},
    )
    assert upload_res.status_code == 200
    dataset_id = upload_res.json()["dataset_id"]

    analysis_res = client.get(f"/analysis/{dataset_id}")
    assert analysis_res.status_code == 200
    report = analysis_res.json()["report"]
    assert report["dataset"]["duplicate_rows"] == 1
    assert report["issues"]["missing"]["Marks"]["missing_count"] == 1

    # Protect Target from removal
    blocked = client.post(
        f"/cleaning/{dataset_id}",
        json={"remove_columns": ["Target"], "target_column": "Target"},
    )
    assert blocked.status_code == 400

    # Clean dataset while dropping Email
    clean_res = client.post(
        f"/cleaning/{dataset_id}",
        json={"remove_columns": ["Email"], "target_column": "Target"},
    )
    assert clean_res.status_code == 200
    clean_body = clean_res.json()
    assert "Email" not in clean_body["cleaned_dataset"]["column_names"]
    assert clean_body["validation"]["defects"]["duplicates"]["after"] == 0
    assert clean_body["validation"]["defects"]["consistency_issues"]["after"] == 0

    dl_res = client.get(clean_body["cleaned_file"]["download_url"])
    assert dl_res.status_code == 200
    assert "text/csv" in dl_res.headers["content-type"]

    ml_res = client.post(
        f"/ml/{dataset_id}",
        json={"target_column": "Target", "use_cleaned_dataset": True},
    )
    assert ml_res.status_code == 200
    assert ml_res.json()["evaluation"]["task_type"] == "classification"

    cmp_res = client.post(
        f"/ml/compare/{dataset_id}",
        json={"target_column": "Target"},
    )
    assert cmp_res.status_code == 200
    cmp_body = cmp_res.json()
    assert cmp_body["task_type"] == "classification"
    assert "accuracy" in cmp_body["improvement"]["cross_validation"]


def test_regression_pipeline():
    rows = ["Experience,City,Salary"]
    for i in range(25):
        exp = 1 + i * 0.5
        city = "New York" if i % 2 == 0 else "Austin"
        salary = 40000 + i * 2500.5
        rows.append(f"{exp},{city},{salary}")
    csv_bytes = "\n".join(rows).encode("utf-8")

    upload_res = client.post(
        "/upload/",
        files={"file": ("salaries.csv", io.BytesIO(csv_bytes), "text/csv")},
    )
    assert upload_res.status_code == 200
    dataset_id = upload_res.json()["dataset_id"]

    clean_res = client.post(
        f"/cleaning/{dataset_id}",
        json={"remove_columns": [], "target_column": "Salary"},
    )
    assert clean_res.status_code == 200

    ml_res = client.post(
        f"/ml/{dataset_id}",
        json={"target_column": "Salary", "use_cleaned_dataset": True},
    )
    assert ml_res.status_code == 200
    evaluation = ml_res.json()["evaluation"]
    assert evaluation["task_type"] == "regression"
    assert "r2_score" in evaluation
    assert "rmse" in evaluation

    cmp_res = client.post(
        f"/ml/compare/{dataset_id}",
        json={"target_column": "Salary"},
    )
    assert cmp_res.status_code == 200
    cmp_body = cmp_res.json()
    assert cmp_body["task_type"] == "regression"
    assert "r2_score" in cmp_body["improvement"]["cross_validation"]

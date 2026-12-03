# AI Data Quality Doctor

Full-stack platform for **automated dataset quality diagnosis, safe cleaning, and ML performance verification** on CSV and XLSX datasets.

## Features
- **Upload & Profiling**: Validates `.csv` / `.xlsx` files (up to 50 MB) and profiles column types and summary statistics.
- **5-Dimension Quality Scoring**: Scores **Completeness**, **Uniqueness**, **Validity**, **Consistency**, and **Statistical Integrity** (0–100 scale) with interactive Recharts dashboards.
- **Safe Intelligent Cleaning**: Applies median/mode imputation, exact duplicate removal, whitespace trimming, domain range fixes (`Age`, `Marks`/`Score`/`Percentage`), invalid contact nullification, and user-selected column removal with ML target protection.
- **Before vs. After Validation & ML Impact**: Evaluates a Random Forest model (auto-detecting **Classification** or **Regression**) with train/test split and 5-fold cross-validation before and after cleaning.

## Project Structure
```text
├── backend/
│   ├── app/
│   │   ├── api/            # FastAPI routers (upload, analysis, cleaning, ml, ml_comparison)
│   │   ├── main.py         # FastAPI app & CORS setup
│   │   ├── *_analyzer.py   # Dimension analyzers + type detector
│   │   ├── cleaning_engine.py / recommendation_engine.py / validation_service.py
│   │   └── ml_engine.py    # Classification & regression evaluation
│   ├── tests/              # Pytest API integration tests
│   ├── requirements.txt
│   └── requirements-dev.txt
└── frontend/
    ├── src/
    │   ├── api/api.js
    │   ├── components/     # QualityCharts, CleaningPanel, MLResults
    │   └── pages/          # UploadPage, DashboardPage
    └── package.json
```

## Local Setup

### 1. Backend (FastAPI)
```powershell
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload
```
Optional environment variable:
- `ALLOWED_ORIGINS` — Comma-separated CORS origins (defaults to `http://localhost:5173,http://127.0.0.1:5173`).

### 2. Frontend (React + Vite)
```powershell
cd frontend
npm install
npm run dev
```
The frontend reads `VITE_API_BASE_URL` from `frontend/.env` (default `http://127.0.0.1:8000`).

## Running Tests & Checks
```powershell
# Backend tests
cd backend
pip install -r requirements-dev.txt
pytest

# Frontend lint & build
cd frontend
npm run lint
npm run build
```

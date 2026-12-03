import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.upload import router as upload_router
from app.api.analysis import router as analysis_router
from app.api.cleaning import router as cleaning_router
from app.api.ml import router as ml_router
from app.api.ml_comparison import router as ml_comparison_router


app = FastAPI(
    title="AI Data Quality Doctor",
    description="Backend API for automated dataset quality analysis and cleaning",
    version="1.0.0"
)


# ============================================================
# CORS
# ============================================================

default_origins = "http://localhost:5173,http://127.0.0.1:5173"
allowed_origins = [
    origin.strip()
    for origin in os.getenv("ALLOWED_ORIGINS", default_origins).split(",")
    if origin.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============================================================
# API ROUTES
# ============================================================

app.include_router(upload_router)
app.include_router(analysis_router)
app.include_router(cleaning_router)
app.include_router(ml_router)
app.include_router(ml_comparison_router)


# ============================================================
# ROOT
# ============================================================

@app.get("/")
def root():
    return {
        "message": "AI Data Quality Doctor Backend is running"
    }
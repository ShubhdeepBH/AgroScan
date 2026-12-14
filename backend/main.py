"""
FastAPI Backend for Crop Disease Detection Using Deep Learning and Computer Vision.
Provides REST API endpoints for health monitoring and leaf disease prediction.
"""

import os
import re
from contextlib import asynccontextmanager
from pathlib import Path
from typing import List, Optional, Dict, Any
from fastapi import FastAPI, UploadFile, File, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from backend.model import load_model, is_model_ready, predict_image, get_class_count
from backend.pdf_report import generate_diagnosis_pdf

# Directory paths
BASE_DIR = Path(__file__).resolve().parent.parent
FRONTEND_DIR = BASE_DIR / "frontend"
SAMPLE_IMAGES_DIR = BASE_DIR / "sample_images"

# Allowed image MIME types for leaf uploads
ALLOWED_CONTENT_TYPES = {
    "image/jpeg",
    "image/jpg",
    "image/png",
    "image/webp",
    "image/bmp"
}
MAX_FILE_SIZE_BYTES = 10 * 1024 * 1024  # 10 MB maximum upload limit


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan context manager:
    Loads the MobileNetV2 TFLite model and labels into memory ONCE at startup.
    """
    print("[Startup] Initializing Crop Disease Detection Backend...")
    try:
        load_model()
        print("[Startup] Model initialized and ready for inference.")
    except Exception as exc:
        print(f"[Startup Error] Failed to load model: {exc}")
    yield
    print("[Shutdown] Cleaning up resources...")


# Initialize FastAPI app with metadata and lifespan
app = FastAPI(
    title="Crop Disease Detection API",
    description="Deep Learning API for automated plant leaf disease diagnosis and recommendations.",
    version="1.0.0",
    lifespan=lifespan
)

# Enable CORS for local development and frontend communication
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api")
def api_info():
    """API info endpoint."""
    return {
        "project": "Crop Disease Detection Using Deep Learning and Computer Vision",
        "version": "1.0.0",
        "documentation": "/docs",
        "health_endpoint": "/api/health",
        "predict_endpoint": "/api/predict"
    }


@app.get("/api/health")
def health_check():
    """
    Health check endpoint:
    Verifies that the server is operational and the TFLite model is loaded.
    """
    ready = is_model_ready()
    return {
        "status": "ready" if ready else "degraded",
        "model_loaded": ready,
        "classes_count": get_class_count(),
        "architecture": "MobileNetV2 (PlantVillage 38-Class)",
        "framework": "TensorFlow Lite"
    }


@app.post("/api/predict")
async def predict_crop_disease(file: UploadFile = File(...)):
    """
    Predict crop disease from an uploaded leaf image:
    1. Validates file presence and MIME type.
    2. Enforces maximum file size limit.
    3. Preprocesses the image (RGB conversion, 224x224 resize, normalization).
    4. Runs inference through MobileNetV2.
    5. Returns predicted disease, confidence score, and advisory recommendations.
    """
    # 1. Verify model is loaded
    if not is_model_ready():
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="The disease classification model is not ready. Please try again shortly."
        )

    # 2. Validate MIME type
    if file.content_type not in ALLOWED_CONTENT_TYPES:
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail=(
                f"Unsupported file type '{file.content_type}'. "
                f"Please upload a valid image file (JPEG, PNG, or WEBP)."
            )
        )

    # 3. Read image bytes and validate size
    try:
        contents = await file.read()
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Could not read uploaded file: {str(e)}"
        )

    if not contents or len(contents) == 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Uploaded file is empty. Please select a valid leaf image."
        )

    if len(contents) > MAX_FILE_SIZE_BYTES:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail="File size exceeds the 10 MB limit. Please upload a smaller image."
        )

    # 4. Execute multi-stage validation, suitability screening, and inference
    try:
        result = predict_image(contents)
        result["filename"] = file.filename
        return JSONResponse(status_code=status.HTTP_200_OK, content=result)
    except ValueError as val_err:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(val_err)
        )
    except Exception as exc:
        print(f"[Inference Error] {exc}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An internal error occurred while analyzing the leaf image. Please try again."
        )


class ReportRequest(BaseModel):
    """Schema for generating a downloadable PDF diagnosis report."""
    status: str
    filename: Optional[str] = "uploaded_leaf.jpg"
    timestamp: Optional[str] = None
    crop: str
    disease_name: str
    condition_status: str
    confidence: float
    pathogen: Optional[str] = "Unspecified"
    symptoms: Optional[List[str]] = []
    prevention: Optional[str] = ""
    treatment: Optional[str] = ""
    top_3: Optional[List[Dict[str, Any]]] = []


@app.post("/api/report")
def create_diagnosis_report(payload: ReportRequest):
    """
    Generate a downloadable PDF diagnosis report for a successful prediction.
    Rejects requests for uncertain or unsuccessful classifications.
    """
    if payload.status != "success":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="A PDF diagnostic report can only be generated for successful leaf predictions."
        )

    pdf_bytes = generate_diagnosis_pdf(payload.model_dump())
    raw_stem = Path(payload.filename or "leaf_report").stem
    safe_stem = re.sub(r"[^A-Za-z0-9_-]+", "_", raw_stem).strip("_") or "leaf_report"
    download_name = f"AgroScan_Report_{safe_stem}.pdf"

    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{download_name}"'}
    )


# Serve sample images for quick UI demo testing
if SAMPLE_IMAGES_DIR.exists():
    app.mount("/sample_images", StaticFiles(directory=str(SAMPLE_IMAGES_DIR)), name="sample_images")

# Serve frontend single-page application at root
if FRONTEND_DIR.exists():
    app.mount("/", StaticFiles(directory=str(FRONTEND_DIR), html=True), name="frontend")


if __name__ == "__main__":
    import uvicorn

    port = int(os.environ.get("PORT", 8000))
    uvicorn.run("backend.main:app", host="0.0.0.0", port=port)


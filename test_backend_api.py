"""
Automated verification suite for AgroScan Phase 2.
Covers all API endpoints, multi-stage validation pipeline, suitability screening,
uncertainty handling, PDF report generation, and frontend static asset checks.
"""

import io
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
from fastapi.testclient import TestClient

from backend.main import app
from backend.validation import evaluate_prediction_reliability

client = TestClient(app)

BASE_DIR = Path(__file__).resolve().parent
SAMPLE_HEALTHY = BASE_DIR / "sample_images" / "tomato_healthy.jpg"
SAMPLE_EARLY_BLIGHT = BASE_DIR / "sample_images" / "tomato_early_blight.jpg"


def _make_png_bytes(img: Image.Image) -> bytes:
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def test_health_endpoint():
    print("\n--- 1. Testing GET /api/health ---")
    response = client.get("/api/health")
    data = response.json()
    assert response.status_code == 200
    assert data["status"] == "ready"
    assert data["model_loaded"] is True
    assert data["classes_count"] == 38
    print(">>> GET /api/health PASSED.")


def test_predict_healthy_sample():
    print("\n--- 2. Testing POST /api/predict with Tomato Healthy Sample ---")
    assert SAMPLE_HEALTHY.exists(), f"Sample file missing: {SAMPLE_HEALTHY}"
    with open(SAMPLE_HEALTHY, "rb") as f:
        response = client.post(
            "/api/predict",
            files={"file": ("tomato_healthy.jpg", f, "image/jpeg")},
        )
    data = response.json()
    print(f"  Status: {data.get('status')} | Class: {data.get('predicted_class')} ({data.get('confidence')}%)")
    assert response.status_code == 200
    assert data["status"] == "success"
    assert data["predicted_class"] == "tomato healthy"
    assert data["confidence"] >= 60.0
    assert len(data["top_3"]) == 3
    assert "prediction_caution" in data and len(data["prediction_caution"]) > 0
    print(">>> Tomato Healthy Sample PASSED.")
    return data


def test_predict_early_blight_sample():
    print("\n--- 3. Testing POST /api/predict with Tomato Early Blight Sample ---")
    assert SAMPLE_EARLY_BLIGHT.exists(), f"Sample file missing: {SAMPLE_EARLY_BLIGHT}"
    with open(SAMPLE_EARLY_BLIGHT, "rb") as f:
        response = client.post(
            "/api/predict",
            files={"file": ("tomato_early_blight.jpg", f, "image/jpeg")},
        )
    data = response.json()
    print(f"  Status: {data.get('status')} | Class: {data.get('predicted_class')} ({data.get('confidence')}%)")
    assert response.status_code == 200
    assert data["status"] == "success"
    assert data["predicted_class"] == "tomato early blight"
    assert data["confidence"] >= 60.0
    print(">>> Tomato Early Blight Sample PASSED.")


def test_invalid_file_type():
    print("\n--- 4. Testing POST /api/predict with Invalid File Type (Text) ---")
    response = client.post(
        "/api/predict",
        files={"file": ("notes.txt", b"Plain text, not an image.", "text/plain")},
    )
    assert response.status_code == 415
    print(">>> 415 Invalid File Type PASSED.")


def test_empty_upload():
    print("\n--- 5. Testing POST /api/predict with Empty Upload ---")
    response = client.post(
        "/api/predict",
        files={"file": ("empty.jpg", b"", "image/jpeg")},
    )
    assert response.status_code == 400
    print(">>> 400 Empty Upload PASSED.")


def test_corrupted_image():
    print("\n--- 6. Testing POST /api/predict with Corrupted Image ---")
    corrupt_bytes = b"\xff\xd8\xff\xe0\x00\x10JFIF_CORRUPTED_DATA_NO_PIXELS"
    response = client.post(
        "/api/predict",
        files={"file": ("corrupt.jpg", corrupt_bytes, "image/jpeg")},
    )
    assert response.status_code == 400
    assert "corrupt" in response.json()["detail"].lower()
    print(">>> 400 Corrupted Image PASSED.")


def test_very_small_image():
    print("\n--- 7. Testing POST /api/predict with Very Small Image (24x24) ---")
    tiny_img = Image.new("RGB", (24, 24), (50, 140, 50))
    response = client.post(
        "/api/predict",
        files={"file": ("tiny.png", _make_png_bytes(tiny_img), "image/png")},
    )
    assert response.status_code == 400
    assert "too small" in response.json()["detail"].lower()
    print(">>> 400 Very Small Image PASSED.")


def test_unrelated_non_leaf_image():
    print("\n--- 8. Testing POST /api/predict with Synthetic Non-Leaf Image (Transformer Scene) ---")
    # Synthetic electrical transformer against sky and pavement (gray, metallic, blue sky)
    img = Image.new("RGB", (300, 300), (135, 180, 225))
    draw = ImageDraw.Draw(img)
    draw.rectangle([0, 220, 300, 300], fill=(90, 90, 95))
    draw.rectangle([70, 70, 230, 230], fill=(115, 125, 130), outline=(40, 40, 45), width=4)
    for x in range(85, 220, 15):
        draw.rectangle([x, 85, x + 6, 215], fill=(75, 80, 85))
    draw.rectangle([120, 40, 140, 70], fill=(160, 100, 70))
    draw.rectangle([160, 40, 180, 70], fill=(160, 100, 70))

    response = client.post(
        "/api/predict",
        files={"file": ("transformer_synth.png", _make_png_bytes(img), "image/png")},
    )
    data = response.json()
    print(f"  Status: {data.get('status')} | Message: {data.get('message')}")
    print(f"  Reason: {data.get('reason')}")
    assert response.status_code == 200
    assert data["status"] == "unsuitable"
    assert "suitable plant leaf" in data["message"].lower()
    print(">>> Unrelated Non-Leaf Screening PASSED.")


def test_uncertain_prediction_handling():
    print("\n--- 9. Testing Stage 4 Uncertain Prediction Handling ---")
    # Verify unit threshold logic directly
    low_conf = evaluate_prediction_reliability(48.0, 25.0)
    assert low_conf["reliable"] is False
    narrow_margin = evaluate_prediction_reliability(64.0, 55.0)
    assert narrow_margin["reliable"] is False

    # Test end-to-end /api/predict with a blurred (out-of-focus) copy of the healthy tomato sample
    # which passes Stage 2 foliage screening but produces split/low confidence in Stage 4
    with Image.open(SAMPLE_HEALTHY) as healthy_img:
        blurred_leaf = healthy_img.filter(ImageFilter.GaussianBlur(radius=2.0))

    response = client.post(
        "/api/predict",
        files={"file": ("blurred_leaf.png", _make_png_bytes(blurred_leaf), "image/png")},
    )
    data = response.json()
    print(f"  End-to-end ambiguous test -> Status: {data.get('status')} | Conf: {data.get('confidence')}% | Margin: {data.get('margin')}")
    assert response.status_code == 200
    assert data["status"] == "uncertain"
    assert "unable to make a reliable prediction" in data["message"].lower()
    assert "treatment" not in data  # Must not fabricate disease advice on uncertain predictions
    assert len(data["top_3"]) == 3
    print(">>> Uncertain Prediction Handling PASSED.")


def test_pdf_report_generation(valid_prediction: dict):
    print("\n--- 10. Testing POST /api/report (PDF Generation & Rejection Guard) ---")
    # 1. Successful prediction generates a valid PDF
    response = client.post("/api/report", json=valid_prediction)
    assert response.status_code == 200
    assert response.headers.get("content-type") == "application/pdf"
    assert "attachment;" in response.headers.get("content-disposition", "")
    pdf_bytes = response.content
    assert pdf_bytes.startswith(b"%PDF-1.4")
    assert b"%%EOF" in pdf_bytes[-32:]
    assert b"AgroScan" in pdf_bytes
    assert b"tomato_healthy.jpg" in pdf_bytes
    assert b"Healthy Leaf" in pdf_bytes
    print(f"  Generated valid PDF ({len(pdf_bytes)} bytes).")

    # 2. Uncertain predictions must NOT generate a PDF report
    uncertain_payload = {
        "status": "uncertain",
        "filename": "uncertain.png",
        "crop": "Unknown",
        "disease_name": "Unknown",
        "condition_status": "Uncertain",
        "confidence": 40.0,
    }
    bad_resp = client.post("/api/report", json=uncertain_payload)
    assert bad_resp.status_code == 400
    print(">>> PDF Report Generation & Guard PASSED.")


def test_frontend_static_and_feature_hooks():
    print("\n--- 11. Testing Frontend Static Serving & Feature Hooks ---")
    r_index = client.get("/")
    assert r_index.status_code == 200
    assert "AgroScan" in r_index.text
    for elem_id in ["statTotal", "historyList", "clearHistoryBtn", "downloadReportBtn", "unsuitableView", "uncertainView"]:
        assert elem_id in r_index.text, f"Missing UI hook: {elem_id}"

    r_css = client.get("/style.css")
    assert r_css.status_code == 200

    r_js = client.get("/app.js")
    assert r_js.status_code == 200
    assert "agroscan_history_v1" in r_js.text
    assert "/api/report" in r_js.text
    print(">>> Frontend Static Serving & Feature Hooks PASSED.")


if __name__ == "__main__":
    print("========================================")
    print("STARTING AGROSCAN PHASE 2 VERIFICATION")
    print("========================================")

    with client:
        test_health_endpoint()
        valid_result = test_predict_healthy_sample()
        test_predict_early_blight_sample()
        test_invalid_file_type()
        test_empty_upload()
        test_corrupted_image()
        test_very_small_image()
        test_unrelated_non_leaf_image()
        test_uncertain_prediction_handling()
        test_pdf_report_generation(valid_result)
        test_frontend_static_and_feature_hooks()

    print("\n========================================")
    print("ALL PHASE 2 VERIFICATION TESTS PASSED!")
    print("========================================")

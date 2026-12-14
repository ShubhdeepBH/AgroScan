# AgroScan — Crop Disease Detection Using Deep Learning and Computer Vision

An end-to-end college project web application built with **Python, FastAPI, Pillow, NumPy, and TensorFlow Lite** for automated crop leaf disease screening, diagnosis, PDF reporting, and session analytics.

---

## Project Architecture

```text
c:\PBL_AG\
├── backend\
│   ├── __init__.py          # Package initializer
│   ├── main.py              # FastAPI app, static mounts, REST endpoints (/api/health, /api/predict, /api/report)
│   ├── validation.py        # Multi-stage image validation, CV suitability screening, reliability checks
│   ├── model.py             # Preprocessing & MobileNetV2 TFLite inference engine (loaded once at startup)
│   ├── disease_info.py      # Disease advisory dictionary for 38 PlantVillage classes
│   └── pdf_report.py        # Lightweight pure-Python A4 PDF report generator
├── frontend\
│   ├── index.html           # Semantic HTML5 UI, summary stats bar, multi-state dashboard, history list
│   ├── style.css            # Responsive agricultural-themed stylesheet
│   └── app.js               # Vanilla JS for uploads, multi-state API handling, localStorage history, PDF download
├── models\
│   ├── plant_disease_model.tflite   # Pretrained MobileNetV2 model (11.03 MB, Float32)
│   └── plant_labels.txt             # Exact alphabetical order of 38 PlantVillage class labels
├── sample_images\
│   ├── tomato_healthy.jpg           # Sample healthy tomato leaf
│   └── tomato_early_blight.jpg      # Sample early blight tomato leaf
├── render.yaml              # Render cloud Blueprint (free tier Python web service)
├── .gitignore               # Git exclusions (keeps model weights & samples tracked)
├── test_backend_api.py      # Automated integration & validation test suite
├── requirements.txt         # Core Python dependencies (lightweight LiteRT runtime)
└── README.md                # Project documentation
```

---

## Pretrained Model vs. Application-Level Improvements

It is important for academic evaluation to clearly separate the **original pretrained neural network** from the **application-level engineering** built around it:

- **Pretrained Model (Unchanged):**
  - Architecture: MobileNetV2 serialized as TensorFlow Lite (`models/plant_disease_model.tflite`, 11.03 MB, Float32).
  - Training Dataset: PlantVillage (Hughes & Salathé, 2015), 54,306 laboratory images across 14 crops and 38 classes.
  - Preprocessing: Standard RGB conversion, bilinear resize to `224 × 224`, linear pixel scaling `[0, 255] → [0.0, 1.0]`, tensor shape `(1, 224, 224, 3)`.
  - **Note:** The model weights, labels, and training accuracy have **not** been retrained or modified.

- **Application-Level Phase 2 Improvements (Newly Built):**
  1. **Multi-Stage Image Suitability Validation Pipeline (`backend/validation.py`):**
     - **Stage 1 (File & Geometry Validation):** Safely decodes image bytes (`Image.load()`), verifies supported image formats (`JPEG`, `PNG`, `WEBP`, `BMP`), enforces `<= 10 MB` file size, rejects dimensions `< 64 × 64` px, and rejects extreme aspect ratios (`> 6:1`).
     - **Stage 2 (Heuristic Leaf Suitability Screening):** Uses Pillow + NumPy to evaluate color variance, edge density, and foliage-like HSV distributions (covering both green chlorophyll and yellow/brown diseased leaf tissue, plus center-frame foliage presence) to filter out blank frames, random noise, and unrelated non-leaf photos before running inference.
     - **Stage 3 (Model Inference):** Executes the unchanged MobileNetV2 TFLite model only on images passing Stage 1 & 2.
     - **Stage 4 (Prediction Reliability Check):** Evaluates top-1 Softmax probability (`>= 60%`) and top-1 vs. top-2 class margin (`>= 15` percentage points). Ambiguous results return an `"uncertain"` response instead of a forced diagnosis or treatment advice.
  2. **Prediction Transparency (`frontend/app.js`):** Renders distinct states for invalid uploads, unsuitable non-leaf images, uncertain predictions (with explanation and unconfirmed top-3 scores), and successful diagnoses.
  3. **Prediction History & Dashboard Summary (`frontend/app.js`):** Persists lightweight metadata (filename, timestamp, crop, disease, condition, confidence — no large image data) for successful diagnoses in browser `localStorage`, driving a compact analytics strip and clickable history list. Rejected/uncertain uploads are excluded.
  4. **Downloadable PDF Diagnosis Report (`backend/pdf_report.py` & `POST /api/report`):** Generates a clean, self-contained A4 PDF report for successful predictions containing metadata, top-3 scores, observable symptoms, prevention, treatment, and scientific disclaimers.

---

## API Endpoints

| Method | Endpoint | Purpose |
| :--- | :--- | :--- |
| `GET` | `/api/health` | Returns backend readiness, loaded model status, and class count (38). |
| `POST` | `/api/predict` | Accepts multipart `file` upload; runs 4-stage validation + inference and returns `status` (`"success"`, `"uncertain"`, or `"unsuitable"`), or HTTP `400`/`415` for invalid files. |
| `POST` | `/api/report` | Accepts a `"success"` diagnosis JSON payload and returns an `application/pdf` report download (`400` if status is not `"success"`). |
| `GET` | `/` | Serves the AgroScan single-page frontend application. |

---

## Installation & Running Locally (Windows)

1. Install dependencies (no extra PDF or PyTorch dependencies required):
   ```powershell
   cd c:\PBL_AG
   pip install -r requirements.txt
   ```
2. Start the FastAPI server:
   ```powershell
   uvicorn backend.main:app --host 127.0.0.1 --port 8000 --reload
   ```
3. Open in your browser:
   - **Web Application:** [http://127.0.0.1:8000](http://127.0.0.1:8000)
   - **Swagger API Docs:** [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
   - **Health Check:** [http://127.0.0.1:8000/api/health](http://127.0.0.1:8000/api/health)

---

## Running Automated Verification Tests

```powershell
cd c:\PBL_AG
python test_backend_api.py
```

---

## Cloud Deployment (Render)

AgroScan is pre-configured for **Render** using [render.yaml](render.yaml) (Python web service, free plan).

### Memory & Free Tier Practicality

- Full `tensorflow` + TFLite measured **~406.6 MB RSS** just to load the interpreter and model, leaving very little headroom inside Render's **512 MB RAM** Free Tier limit.
- Switching `requirements.txt` to Google's lightweight **`ai-edge-litert`** runtime (with automatic fallback to `tensorflow.lite` in `backend/model.py`) keeps the full FastAPI server + loaded MobileNetV2 model comfortably inside the 512 MB Free Tier RAM budget and dramatically speeds up cloud builds (~21 MB wheel vs. ~600 MB TensorFlow).
- **Free Tier Trade-offs:** Render's free tier spins down after 15 minutes of inactivity (first request cold-start takes ~20–40 seconds) and provides 512 MB RAM / 0.1 CPU. This is practical for academic demos and vivas; concurrent high-resolution uploads or heavy traffic would warrant a paid instance.

### Deploying to Render

1. Push the repository to GitHub (private or public).
2. In the [Render Dashboard](https://dashboard.render.com/), choose **New → Blueprint** (or **New → Web Service**) and connect your `AgroScan` repository.
3. Render automatically reads `render.yaml`:
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `uvicorn backend.main:app --host 0.0.0.0 --port $PORT`
   - **Health Check Path:** `/api/health`
4. Wait for the first deploy to finish and verify `/api/health` returns `"status": "ready"`.

---

## Known Limitations

1. **Heuristic Screening Limitations:** Stage 2 computer-vision screening inspects color palettes, variance, and edge density. It cannot perform general object recognition: green non-leaf objects (e.g., green fabric or grass) may still pass screening, and unusually lit or heavily discolored leaves could trigger a conservative suitability rejection.
2. **Domain Shift ("The PlantVillage Gap"):** The underlying MobileNetV2 model was trained exclusively on detached leaves against uniform laboratory backgrounds. Real-world field photographs with soil, harsh shadows, or complex venation relief can cause false disease predictions (such as *Tomato Late Blight*) even with high Softmax scores (*Barbedo, 2018; Geirhos et al., 2020*).
3. **Softmax Scores Are Not Accuracy Guarantees:** High confidence indicates relative separation within the 38 closed-set PlantVillage classes, not verified biological ground truth or out-of-distribution certainty.
4. **Client-Side Storage Scope:** Prediction history and summary counters use browser `localStorage`, so they persist per browser on the user's machine rather than across devices.

"""
Model loader and inference engine for Crop Disease Detection.
Uses a genuine MobileNetV2 TensorFlow Lite model trained on the PlantVillage dataset.
Integrates a multi-stage validation pipeline:
  Stage 1: File & dimension validation
  Stage 2: Lightweight CV leaf-suitability screening
  Stage 3: MobileNetV2 TFLite model inference
  Stage 4: Prediction confidence & class-margin reliability check
"""

import io
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, Any, List, Union

import numpy as np
from PIL import Image

# Prefer lightweight LiteRT runtime (low memory footprint for cloud free tiers),
# falling back to full TensorFlow Lite if ai-edge-litert is unavailable.
try:
    from ai_edge_litert.interpreter import Interpreter as TFLiteInterpreter
    _RUNTIME_NAME = "LiteRT (ai-edge-litert)"
except ImportError:
    try:
        from tflite_runtime.interpreter import Interpreter as TFLiteInterpreter
        _RUNTIME_NAME = "TFLite Runtime"
    except ImportError:
        import tensorflow as tf
        TFLiteInterpreter = tf.lite.Interpreter
        _RUNTIME_NAME = "TensorFlow Lite"

from backend.disease_info import get_disease_info
from backend.validation import (
    validate_image_file,
    screen_leaf_suitability,
    evaluate_prediction_reliability,
)

# Global variables for model state (loaded ONCE at startup)
_interpreter: Optional[Any] = None
_input_index: Optional[int] = None
_output_index: Optional[int] = None
_class_labels: List[str] = []

# Base directory paths
BASE_DIR = Path(__file__).resolve().parent.parent
MODEL_PATH = BASE_DIR / "models" / "plant_disease_model.tflite"
LABELS_PATH = BASE_DIR / "models" / "plant_labels.txt"


def load_model() -> bool:
    """
    Loads the TFLite model and labels into memory once at application startup.
    Returns True if loading was successful, raises Exception otherwise.
    """
    global _interpreter, _input_index, _output_index, _class_labels

    if not MODEL_PATH.exists():
        raise FileNotFoundError(f"Model file not found at: {MODEL_PATH}")

    if not LABELS_PATH.exists():
        raise FileNotFoundError(f"Labels file not found at: {LABELS_PATH}")

    # 1. Load class labels (one per line, exactly 38 classes)
    with open(LABELS_PATH, "r", encoding="utf-8") as f:
        _class_labels = [line.strip() for line in f if line.strip()]

    if len(_class_labels) != 38:
        raise ValueError(
            f"Expected 38 class labels, but found {len(_class_labels)} in {LABELS_PATH}"
        )

    # 2. Initialize the LiteRT / TFLite interpreter and allocate tensors
    _interpreter = TFLiteInterpreter(model_path=str(MODEL_PATH))
    _interpreter.allocate_tensors()

    input_details = _interpreter.get_input_details()
    output_details = _interpreter.get_output_details()

    _input_index = input_details[0]["index"]
    _output_index = output_details[0]["index"]

    print(f"[ModelService] Successfully loaded model from {MODEL_PATH.name} using {_RUNTIME_NAME}")
    print(f"[ModelService] Loaded {len(_class_labels)} disease classes.")
    return True


def is_model_ready() -> bool:
    """Checks if the model and labels are loaded and ready for predictions."""
    return _interpreter is not None and len(_class_labels) == 38


def get_class_count() -> int:
    """Returns the total number of loaded classes."""
    return len(_class_labels)


def get_class_labels() -> List[str]:
    """Returns the list of loaded class labels."""
    return _class_labels


def preprocess_image(image_input: Union[bytes, Image.Image]) -> np.ndarray:
    """
    Preprocesses a leaf image into the format required by MobileNetV2:
    1. Accepts raw bytes or a decoded PIL Image.
    2. Converts to standard 3-channel RGB (removes alpha channels, handles grayscale).
    3. Resizes to 224x224 pixels using bilinear interpolation.
    4. Normalizes pixel values from [0, 255] to [0.0, 1.0] as float32.
    5. Adds batch dimension: (1, 224, 224, 3).
    """
    if isinstance(image_input, Image.Image):
        image = image_input
    else:
        try:
            image = Image.open(io.BytesIO(image_input))
            image.load()
        except Exception as e:
            raise ValueError("Invalid image file. Could not decode image bytes.") from e

    # Convert to RGB to ensure exactly 3 color channels
    if image.mode != "RGB":
        image = image.convert("RGB")

    # Resize to the model's expected resolution (224x224)
    image = image.resize((224, 224), Image.Resampling.BILINEAR)

    # Convert to NumPy array and normalize to [0.0, 1.0]
    img_array = np.array(image, dtype=np.float32) / 255.0

    # Expand dimensions to create batch of size 1: (1, 224, 224, 3)
    input_tensor = np.expand_dims(img_array, axis=0)
    return input_tensor


def predict_image(image_bytes: bytes) -> Dict[str, Any]:
    """
    Executes the multi-stage validation and inference pipeline on uploaded image bytes:
    - Stage 1: Validate decodable image format, dimensions, and aspect ratio.
    - Stage 2: Screen for plausible plant-leaf color/texture suitability.
    - Stage 3: Run MobileNetV2 TFLite forward pass (unchanged weights & preprocessing).
    - Stage 4: Check confidence and top-2 margin to detect uncertain predictions.
    """
    if not is_model_ready():
        raise RuntimeError("Model is not initialized. Please check server logs.")

    caution_message = (
        "Model predictions are probabilistic inferences based on laboratory training data (PlantVillage). "
        "A high softmax score reflects relative class separation within the 38-class training distribution, "
        "and does not guarantee correctness or confirm that an image depicts a valid leaf. "
        "Always cross-reference with observable symptoms and agricultural guidance."
    )

    # Stage 1: File & dimension validation (raises ValueError on corrupt/tiny/invalid images)
    rgb_image, image_meta = validate_image_file(image_bytes)

    # Stage 2: Heuristic image suitability screening
    screening = screen_leaf_suitability(rgb_image)
    if not screening["suitable"]:
        return {
            "status": "unsuitable",
            "message": (
                "This image does not appear to contain a suitable plant leaf. "
                "Please upload a clear photograph of a single plant leaf."
            ),
            "reason": screening["reason"],
            "screening_metrics": screening["metrics"],
            "image_meta": image_meta,
            "prediction_caution": caution_message,
        }

    # Stage 3: Preprocess validated image and run MobileNetV2 TFLite inference
    input_tensor = preprocess_image(rgb_image)
    _interpreter.set_tensor(_input_index, input_tensor)
    _interpreter.invoke()

    # Retrieve output probabilities (shape: 38)
    probabilities = _interpreter.get_tensor(_output_index)[0]

    # Extract top-3 candidate classes
    top_3_indices = np.argsort(probabilities)[-3:][::-1]
    top_3_predictions = [
        {
            "class_index": int(idx),
            "label": _class_labels[idx],
            "confidence": round(float(probabilities[idx]) * 100.0, 2)
        }
        for idx in top_3_indices
    ]

    top_index = int(top_3_indices[0])
    top_confidence = top_3_predictions[0]["confidence"]
    second_confidence = top_3_predictions[1]["confidence"]
    predicted_label = _class_labels[top_index]

    # Stage 4: Check prediction reliability (confidence & top-2 class margin)
    reliability = evaluate_prediction_reliability(top_confidence, second_confidence)
    timestamp_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    if not reliability["reliable"]:
        return {
            "status": "uncertain",
            "message": "Unable to make a reliable prediction. Please upload a clearer photograph of the leaf.",
            "reason": reliability["reason"],
            "confidence": top_confidence,
            "margin": reliability["margin"],
            "predicted_class": predicted_label,
            "top_3": top_3_predictions,
            "screening_metrics": screening["metrics"],
            "image_meta": image_meta,
            "timestamp": timestamp_str,
            "prediction_caution": caution_message,
        }

    # Confident prediction: attach verified PlantVillage disease advisory
    disease_details = get_disease_info(predicted_label)

    return {
        "status": "success",
        "predicted_class": predicted_label,
        "confidence": top_confidence,
        "margin": reliability["margin"],
        "class_index": top_index,
        "crop": disease_details["crop"],
        "disease_name": disease_details["disease"],
        "condition_status": disease_details["status"],
        "pathogen": disease_details["pathogen"],
        "description": disease_details["description"],
        "symptoms": disease_details["symptoms"],
        "prevention": disease_details["prevention"],
        "treatment": disease_details["treatment"],
        "top_3": top_3_predictions,
        "screening_metrics": screening["metrics"],
        "image_meta": image_meta,
        "timestamp": timestamp_str,
        "prediction_caution": caution_message,
    }

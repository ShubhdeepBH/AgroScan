"""
Multi-stage image validation and suitability screening for AgroScan.

Stage 1: File decoding, format verification, dimension checks, and aspect-ratio bounds.
Stage 2: Lightweight computer-vision screening (Pillow + NumPy) to check whether an image
         plausibly depicts plant foliage rather than blank frames, pure noise, or unrelated objects.
Stage 4: Prediction reliability checks using configurable confidence and margin thresholds.

Limitations:
Heuristic computer-vision screening cannot guarantee perfect object recognition. It inspects
color distributions, spatial variation, and edge density, so non-leaf green objects may still pass
while heavily shadowed or unusual backgrounds can affect results. Thresholds are kept conservative
so genuine healthy and diseased leaves are not unnecessarily rejected.
"""

import io
from typing import Dict, Any, Tuple
import numpy as np
from PIL import Image, UnidentifiedImageError

# =============================================================================
# Configurable Validation & Reliability Thresholds
# =============================================================================

# Stage 1: File & geometry limits
ALLOWED_IMAGE_FORMATS = {"JPEG", "PNG", "WEBP", "BMP"}
MIN_IMAGE_WIDTH = 64
MIN_IMAGE_HEIGHT = 64
MAX_ASPECT_RATIO = 6.0

# Stage 2: Conservative CV suitability screening limits (224x224 normalized [0, 1])
MIN_COLOR_STD = 0.015             # Reject blank / solid-color frames
MIN_EDGE_MEAN = 0.0015            # Reject completely flat images
MAX_EDGE_MEAN = 0.145             # Reject pure high-frequency random noise / static
MIN_VEG_RATIO_GLOBAL = 0.08       # At least 8% green or yellow-brown foliage pixels
MIN_VEG_RATIO_CENTER = 0.12       # At least 12% foliage pixels in center 60% crop
MAX_UNNATURAL_HUE_NO_GREEN = 0.35 # Reject saturated blue/cyan/magenta/red scenes when green < 3%
MIN_GREEN_WHEN_UNNATURAL = 0.03   # Allow non-green backgrounds (e.g. blue sky/denim) if leaf green >= 3%

# Stage 4: Prediction reliability thresholds (in percentage points, 0-100)
MIN_CONFIDENCE_THRESHOLD = 60.0   # Minimum top-1 Softmax score to present a definite diagnosis
MIN_MARGIN_THRESHOLD = 15.0       # Minimum gap between top-1 and top-2 Softmax scores


def validate_image_file(image_bytes: bytes) -> Tuple[Image.Image, Dict[str, Any]]:
    """
    Stage 1: Safely decode uploaded bytes and verify image format and dimensions.
    Returns a decoded RGB PIL Image and basic metadata, or raises ValueError.
    """
    if not image_bytes:
        raise ValueError("Uploaded file is empty. Please select a valid leaf image.")

    try:
        image = Image.open(io.BytesIO(image_bytes))
        img_format = (image.format or "").upper()
        # Force full pixel decoding to catch truncated or corrupted files
        image.load()
    except (UnidentifiedImageError, OSError, SyntaxError, ValueError) as exc:
        raise ValueError(
            "The uploaded file appears to be corrupted or is not a valid image."
        ) from exc

    if img_format and img_format not in ALLOWED_IMAGE_FORMATS:
        raise ValueError(
            f"Unsupported image format '{img_format}'. Please upload a JPEG, PNG, or WEBP image."
        )

    width, height = image.size
    if width < MIN_IMAGE_WIDTH or height < MIN_IMAGE_HEIGHT:
        raise ValueError(
            f"Image resolution ({width}x{height} px) is too small for reliable analysis. "
            f"Minimum supported size is {MIN_IMAGE_WIDTH}x{MIN_IMAGE_HEIGHT} pixels."
        )

    aspect_ratio = max(width / height, height / width)
    if aspect_ratio > MAX_ASPECT_RATIO:
        raise ValueError(
            f"Image aspect ratio ({width}x{height}) is too extreme. "
            "Please upload a standard photograph centered on the leaf."
        )

    rgb_image = image.convert("RGB") if image.mode != "RGB" else image
    return rgb_image, {"width": width, "height": height, "format": img_format}


def screen_leaf_suitability(rgb_image: Image.Image) -> Dict[str, Any]:
    """
    Stage 2: Lightweight computer-vision screening to estimate whether the image
    contains a plausible plant-leaf subject.

    Checks:
    1. Color variance and edge density (rejects blank images and pure random noise).
    2. Plant-foliage color palette (both chlorophyll greens and diseased yellows/browns).
    3. Center-region foliage presence so centered leaves on non-green backgrounds pass,
       while unrelated objects (e.g., vehicles, buildings, transformers, sky) are flagged.
    """
    resized = rgb_image.resize((224, 224), Image.Resampling.BILINEAR)
    rgb = np.array(resized, dtype=np.float32) / 255.0
    hsv = np.array(resized.convert("HSV"), dtype=np.float32)

    # Convert Pillow HSV [0..255] to standard ranges: Hue [0..360], Sat [0..1], Val [0..1]
    hue = hsv[:, :, 0] * (360.0 / 255.0)
    sat = hsv[:, :, 1] / 255.0
    val = hsv[:, :, 2] / 255.0

    # 1. Color variance and spatial gradient (edge) statistics
    color_std = float(np.mean(np.std(rgb, axis=(0, 1))))
    gray = 0.299 * rgb[:, :, 0] + 0.587 * rgb[:, :, 1] + 0.114 * rgb[:, :, 2]
    edge_x = np.abs(np.diff(gray, axis=1))
    edge_y = np.abs(np.diff(gray, axis=0))
    edge_mean = float((np.mean(edge_x) + np.mean(edge_y)) / 2.0)

    if color_std < MIN_COLOR_STD or edge_mean < MIN_EDGE_MEAN:
        return {
            "suitable": False,
            "reason": (
                "The image appears blank or lacks sufficient visual detail/texture "
                f"(color variation={color_std:.3f}, edge detail={edge_mean:.4f})."
            ),
            "metrics": {"color_std": round(color_std, 4), "edge_mean": round(edge_mean, 4)},
        }

    if edge_mean > MAX_EDGE_MEAN:
        return {
            "suitable": False,
            "reason": (
                "The image contains excessive high-frequency noise or visual static "
                f"rather than natural leaf surfaces (edge density={edge_mean:.3f})."
            ),
            "metrics": {"color_std": round(color_std, 4), "edge_mean": round(edge_mean, 4)},
        }

    # 2. Plant foliage hues (green chlorophyll + yellow/amber/brown necrotic lesions)
    green_mask = (hue >= 38.0) & (hue <= 168.0) & (sat >= 0.12) & (val >= 0.10)
    yellow_brown_mask = (hue >= 14.0) & (hue < 38.0) & (sat >= 0.16) & (val >= 0.10)
    veg_mask = green_mask | yellow_brown_mask

    # Unnatural non-foliage saturated hues (blue, cyan, purple, magenta, pure red)
    unnatural_mask = (hue > 175.0) & (hue < 345.0) & (sat >= 0.18) & (val >= 0.15)

    green_ratio = float(np.mean(green_mask))
    veg_ratio = float(np.mean(veg_mask))
    center_veg_ratio = float(np.mean(veg_mask[45:179, 45:179]))
    unnatural_ratio = float(np.mean(unnatural_mask))

    metrics = {
        "green_ratio": round(green_ratio, 3),
        "foliage_ratio": round(veg_ratio, 3),
        "center_foliage_ratio": round(center_veg_ratio, 3),
        "unnatural_hue_ratio": round(unnatural_ratio, 3),
        "edge_mean": round(edge_mean, 4),
    }

    # Check if image lacks plausible plant foliage colors globally or centrally
    if veg_ratio < MIN_VEG_RATIO_GLOBAL or center_veg_ratio < MIN_VEG_RATIO_CENTER:
        return {
            "suitable": False,
            "reason": (
                "Insufficient plant-leaf coloration or foliage structure detected in the frame "
                f"(foliage coverage={veg_ratio * 100:.1f}%, center={center_veg_ratio * 100:.1f}%)."
            ),
            "metrics": metrics,
        }

    # Check if scene is dominated by non-botanical saturated colors with virtually no green
    if green_ratio < MIN_GREEN_WHEN_UNNATURAL and unnatural_ratio > MAX_UNNATURAL_HUE_NO_GREEN:
        return {
            "suitable": False,
            "reason": (
                "The color profile is dominated by non-foliage tones (such as blue, gray, or bright artificial hues) "
                "with negligible chlorophyll green present."
            ),
            "metrics": metrics,
        }

    return {"suitable": True, "reason": "Passed lightweight leaf suitability screening.", "metrics": metrics}


def evaluate_prediction_reliability(
    top_confidence: float,
    second_confidence: float,
    min_confidence: float = MIN_CONFIDENCE_THRESHOLD,
    min_margin: float = MIN_MARGIN_THRESHOLD,
) -> Dict[str, Any]:
    """
    Stage 4: Evaluate prediction certainty using top-1 Softmax probability and top-1 vs top-2 margin.
    Note: Softmax confidence measures relative separation across the 38 known classes and does NOT
    guarantee diagnostic correctness or prove that the input is an in-distribution leaf.
    """
    margin = round(top_confidence - second_confidence, 2)

    if top_confidence < min_confidence:
        return {
            "reliable": False,
            "margin": margin,
            "reason": (
                f"Top model score ({top_confidence:.1f}%) is below the reliability threshold "
                f"({min_confidence:.0f}%), indicating weak class separation."
            ),
        }

    if margin < min_margin:
        return {
            "reliable": False,
            "margin": margin,
            "reason": (
                f"The gap between the top two candidate classes is only {margin:.1f} percentage points "
                f"(below the {min_margin:.0f}-point margin threshold), making the result ambiguous."
            ),
        }

    return {
        "reliable": True,
        "margin": margin,
        "reason": "Prediction meets configured confidence and class-margin thresholds.",
    }

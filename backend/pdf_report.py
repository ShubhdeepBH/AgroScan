"""
Lightweight pure-Python PDF report generator for AgroScan.
Generates a clean, self-contained A4 PDF diagnosis report using standard PDF 1.4
vector primitives and built-in Helvetica fonts (zero extra third-party dependencies).
"""

import textwrap
from datetime import datetime
from typing import Dict, Any, List


def _sanitize_pdf_text(text: Any) -> str:
    """Escape PDF literal string special characters and normalize to printable ASCII."""
    s = str(text or "")
    s = (
        s.replace("\u2014", "-")
        .replace("\u2013", "-")
        .replace("\u2018", "'")
        .replace("\u2019", "'")
        .replace("\u201c", '"')
        .replace("\u201d", '"')
        .replace("\u2022", "*")
    )
    s = s.encode("ascii", "replace").decode("ascii")
    return s.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def generate_diagnosis_pdf(report_data: Dict[str, Any]) -> bytes:
    """
    Build a structured A4 PDF report for a successful AgroScan diagnosis.
    Returns raw PDF bytes ready for HTTP download.
    """
    page_w, page_h = 595, 842  # Standard A4 in points
    margin_x = 45
    content_w = page_w - 2 * margin_x

    cmds: List[str] = []

    def draw_rect(x: float, y: float, w: float, h: float, rgb: tuple, fill: bool = True, stroke_rgb: tuple = None):
        if fill:
            cmds.append(f"{rgb[0]:.3f} {rgb[1]:.3f} {rgb[2]:.3f} rg")
            cmds.append(f"{x:.1f} {y:.1f} {w:.1f} {h:.1f} re f")
        if stroke_rgb:
            cmds.append(f"{stroke_rgb[0]:.3f} {stroke_rgb[1]:.3f} {stroke_rgb[2]:.3f} RG 0.8 w")
            cmds.append(f"{x:.1f} {y:.1f} {w:.1f} {h:.1f} re S")

    def draw_text(x: float, y: float, text: str, size: int = 10, bold: bool = False, rgb: tuple = (0.06, 0.09, 0.16)):
        font = "F2" if bold else "F1"
        safe = _sanitize_pdf_text(text)
        cmds.append(f"BT /{font} {size} Tf {rgb[0]:.3f} {rgb[1]:.3f} {rgb[2]:.3f} rg {x:.1f} {y:.1f} Td ({safe}) Tj ET")

    def draw_wrapped(x: float, y_start: float, text: str, max_chars: int = 90, size: int = 9, line_h: float = 13.0, bold: bool = False, rgb: tuple = (0.28, 0.33, 0.41)) -> float:
        lines = textwrap.wrap(str(text or ""), width=max_chars) or [""]
        y_curr = y_start
        for line in lines:
            draw_text(x, y_curr, line, size=size, bold=bold, rgb=rgb)
            y_curr -= line_h
        return y_curr

    # 1. Header Banner (Forest Green #1b4332)
    draw_rect(0, page_h - 86, page_w, 86, (0.106, 0.263, 0.196))
    draw_text(margin_x, page_h - 38, "AgroScan - Plant Leaf Diagnostic Report", size=18, bold=True, rgb=(1.0, 1.0, 1.0))
    draw_text(margin_x, page_h - 58, "Crop Disease Detection Using Deep Learning & Computer Vision (MobileNetV2 TFLite)", size=9, bold=False, rgb=(0.82, 0.98, 0.90))

    # 2. Metadata Summary Box
    y = page_h - 108
    draw_rect(margin_x, y - 92, content_w, 92, (0.965, 0.980, 0.988), stroke_rgb=(0.88, 0.91, 0.94))

    filename = report_data.get("filename") or "uploaded_leaf.jpg"
    timestamp = report_data.get("timestamp") or datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    crop = report_data.get("crop") or "Unknown Crop"
    disease = report_data.get("disease_name") or report_data.get("predicted_class") or "Unknown"
    cond_status = report_data.get("condition_status") or "Unknown"
    pathogen = report_data.get("pathogen") or "Unspecified"
    confidence = float(report_data.get("confidence") or 0.0)

    draw_text(margin_x + 12, y - 20, "Uploaded File:", size=9, bold=True)
    draw_text(margin_x + 105, y - 20, str(filename)[:42], size=9)
    draw_text(margin_x + 315, y - 20, "Analysis Date:", size=9, bold=True)
    draw_text(margin_x + 395, y - 20, str(timestamp)[:24], size=9)

    draw_text(margin_x + 12, y - 40, "Predicted Crop:", size=9, bold=True)
    draw_text(margin_x + 105, y - 40, crop, size=9)
    draw_text(margin_x + 315, y - 40, "Status:", size=9, bold=True)
    status_color = (0.086, 0.639, 0.290) if "healthy" in cond_status.lower() else (0.863, 0.149, 0.149)
    draw_text(margin_x + 395, y - 40, cond_status, size=9, bold=True, rgb=status_color)

    draw_text(margin_x + 12, y - 60, "Diagnosis:", size=9, bold=True)
    draw_text(margin_x + 105, y - 60, f"{disease} ({pathogen})"[:52], size=9, bold=True)
    draw_text(margin_x + 12, y - 80, "Model Score:", size=9, bold=True)
    draw_text(margin_x + 105, y - 80, f"{confidence:.2f}% (Softmax score across 38 classes; not a guarantee of correctness)", size=9)

    y -= 114

    # 3. Top-3 Candidate Predictions
    draw_text(margin_x, y, "TOP-3 MODEL CANDIDATE PREDICTIONS", size=10, bold=True, rgb=(0.106, 0.263, 0.196))
    y -= 6
    draw_rect(margin_x, y - 1, content_w, 1, (0.85, 0.89, 0.92))
    y -= 16

    top_3 = report_data.get("top_3") or []
    for idx, item in enumerate(top_3[:3], start=1):
        lbl = item.get("label", "unknown")
        conf = float(item.get("confidence", 0.0))
        draw_text(margin_x + 8, y, f"{idx}. {lbl}", size=9, bold=(idx == 1))
        draw_text(margin_x + 380, y, f"{conf:.2f}%", size=9, bold=(idx == 1))
        y -= 14

    y -= 10

    # 4. Observable Symptoms
    draw_text(margin_x, y, "OBSERVABLE SYMPTOMS", size=10, bold=True, rgb=(0.106, 0.263, 0.196))
    y -= 6
    draw_rect(margin_x, y - 1, content_w, 1, (0.85, 0.89, 0.92))
    y -= 16

    symptoms = report_data.get("symptoms") or ["No specific symptoms recorded."]
    for sym in symptoms[:5]:
        y = draw_wrapped(margin_x + 8, y, f"* {sym}", max_chars=88, size=9, line_h=12.5)
        y -= 2

    y -= 10

    # 5. Prevention Recommendations
    draw_text(margin_x, y, "CULTURAL PREVENTION RECOMMENDATIONS", size=10, bold=True, rgb=(0.106, 0.263, 0.196))
    y -= 6
    draw_rect(margin_x, y - 1, content_w, 1, (0.85, 0.89, 0.92))
    y -= 16
    y = draw_wrapped(margin_x + 6, y, report_data.get("prevention") or "Maintain standard crop hygiene and monitoring.", max_chars=90, size=9, line_h=13.0)

    y -= 12

    # 6. Treatment & Management Recommendations
    draw_text(margin_x, y, "MANAGEMENT & TREATMENT RECOMMENDATIONS", size=10, bold=True, rgb=(0.106, 0.263, 0.196))
    y -= 6
    draw_rect(margin_x, y - 1, content_w, 1, (0.85, 0.89, 0.92))
    y -= 16
    y = draw_wrapped(margin_x + 6, y, report_data.get("treatment") or "No intervention indicated.", max_chars=90, size=9, line_h=13.0)

    # 7. Scientific Disclaimer Box at bottom
    disclaimer_y = 118
    draw_rect(margin_x, 42, content_w, 84, (1.0, 0.984, 0.922), stroke_rgb=(0.96, 0.62, 0.04))
    draw_text(margin_x + 10, disclaimer_y - 10, "SCIENTIFIC & MODEL LIMITATION DISCLAIMER", size=9, bold=True, rgb=(0.57, 0.25, 0.05))
    disclaimer_text = (
        "AgroScan is an experimental academic demonstration powered by a MobileNetV2 TFLite model trained on "
        "PlantVillage laboratory imagery. Softmax confidence scores measure relative fit among 38 closed-set "
        "classes and do not guarantee real-world biological accuracy, especially under outdoor lighting, soil "
        "backgrounds, or shadows. Always verify diagnoses with an agronomist or plant pathology lab before treatment."
    )
    draw_wrapped(margin_x + 10, disclaimer_y - 25, disclaimer_text, max_chars=92, size=8, line_h=11.0, rgb=(0.47, 0.21, 0.06))

    # Assemble PDF 1.4 objects cleanly with exact byte offsets
    stream_bytes = "\n".join(cmds).encode("ascii")

    objects = [
        b"1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n",
        b"2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n",
        f"3 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {page_w} {page_h}] /Resources << /Font << /F1 4 0 R /F2 5 0 R >> >> /Contents 6 0 R >>\nendobj\n".encode("ascii"),
        b"4 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>\nendobj\n",
        b"5 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold >>\nendobj\n",
        f"6 0 obj\n<< /Length {len(stream_bytes)} >>\nstream\n".encode("ascii") + stream_bytes + b"\nendstream\nendobj\n",
    ]

    pdf_parts = [b"%PDF-1.4\n"]
    offsets = [0]
    current_offset = len(pdf_parts[0])
    for obj in objects:
        offsets.append(current_offset)
        pdf_parts.append(obj)
        current_offset += len(obj)

    xref_offset = current_offset
    xref_lines = [f"xref\n0 {len(objects) + 1}\n0000000000 65535 f \n"]
    for off in offsets[1:]:
        xref_lines.append(f"{off:010d} 00000 n \n")
    trailer = (
        f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\nstartxref\n{xref_offset}\n%%EOF\n"
    )
    pdf_parts.append("".join(xref_lines).encode("ascii"))
    pdf_parts.append(trailer.encode("ascii"))
    return b"".join(pdf_parts)

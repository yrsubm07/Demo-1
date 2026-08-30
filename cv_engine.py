"""
MetrIQ Computer Vision Module
OpenCV-based Image Quality Assessment, Layout Region Detection, and Visual Font Height Analysis.
"""

from __future__ import annotations

from typing import Any, Dict, List, Tuple
import cv2
import numpy as np
from PIL import Image


def assess_image_quality(pil_image: Image.Image) -> Dict[str, Any]:
    """
    Evaluate package photograph quality: resolution, blur, glare, lighting, and overall OCR suitability.
    """
    # Convert PIL Image to OpenCV BGR format
    cv_img = cv2.cvtColor(np.array(pil_image.convert("RGB")), cv2.COLOR_RGB2BGR)
    gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)
    height, width = gray.shape

    # 1. Resolution Score
    total_pixels = width * height
    min_pixels = 800 * 600
    res_score = min(100.0, (total_pixels / min_pixels) * 100.0)

    # 2. Blur Assessment (Laplacian Variance)
    laplacian_var = cv2.Laplacian(gray, cv2.CV_64F).var()
    # Variance > 100 is generally sharp; < 30 is blurry
    if laplacian_var >= 150:
        blur_score = 100.0
    elif laplacian_var <= 20:
        blur_score = 20.0
    else:
        blur_score = 20.0 + ((laplacian_var - 20) / 130.0) * 80.0

    # 3. Glare Assessment (High Intensity Pixels > 245)
    glare_pixels = np.sum(gray > 245)
    glare_ratio = glare_pixels / float(total_pixels)
    glare_score = max(0.0, 100.0 - (glare_ratio * 500.0))

    # 4. Overall Weighted Score
    overall_score = round(0.3 * res_score + 0.5 * blur_score + 0.2 * glare_score)
    overall_score = max(0, min(100, overall_score))

    if overall_score >= 85:
        verdict = "EXCELLENT"
        recommendation = "Image quality is optimal for statutory automated OCR scanning."
    elif overall_score >= 65:
        verdict = "GOOD"
        recommendation = "Image quality is suitable for extraction. Some small text may require verification."
    elif overall_score >= 45:
        verdict = "ACCEPTABLE"
        recommendation = "Moderate blur or glare detected. Review extracted fields carefully."
    else:
        verdict = "POOR (RECATCH RECOMMENDED)"
        recommendation = "Image is blurry or low resolution. Capture a sharper label photo under clear lighting."

    return {
        "overall_score": overall_score,
        "verdict": verdict,
        "recommendation": recommendation,
        "metrics": {
            "resolution": f"{width}x{height} px",
            "resolution_score": round(res_score),
            "blur_laplacian_variance": round(laplacian_var, 1),
            "blur_score": round(blur_score),
            "glare_percentage": f"{glare_ratio * 100:.1f}%",
            "glare_score": round(glare_score)
        }
    }


def detect_text_regions(pil_image: Image.Image) -> List[Tuple[int, int, int, int]]:
    """
    Detect candidate text regions and bounding boxes [x, y, w, h] using OpenCV contour analysis.
    """
    cv_img = cv2.cvtColor(np.array(pil_image.convert("RGB")), cv2.COLOR_RGB2BGR)
    gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)

    # Morphological processing to highlight text blocks
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (15, 3))
    grad = cv2.morphologyEx(gray, cv2.MORPH_GRADIENT, kernel)
    _, binary = cv2.threshold(grad, 0, 255, cv2.THRESH_BINARY | cv2.THRESH_OTSU)

    contours, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    boxes = []
    height, width = gray.shape

    for c in contours:
        x, y, w, h = cv2.boundingRect(c)
        # Filter out noise and full-image contours
        if w > 20 and h > 8 and w < width * 0.95 and h < height * 0.8:
            boxes.append((x, y, w, h))

    return sorted(boxes, key=lambda b: (b[1], b[0]))


def estimate_font_height_mm(pil_image: Image.Image, boxes: List[Tuple[int, int, int, int]] = None) -> Dict[str, Any]:
    """
    Estimate character height in mm based on contour bounds.
    Includes explicit warning that uncalibrated camera images provide estimates only.
    """
    if not boxes:
        boxes = detect_text_regions(pil_image)

    if not boxes:
        return {
            "estimated_mm": 1.5,
            "confidence": "Low",
            "note": "Estimated from image — physical verification required."
        }

    # Average contour height in pixels
    heights_px = [b[3] for b in boxes]
    avg_h_px = float(np.median(heights_px))

    # Heuristic conversion factor assuming standard label photo scale (e.g. 10 px ~ 1 mm)
    # Note: Cannot claim mm accuracy without physical reference marker
    estimated_mm = round(avg_h_px / 12.0, 1)
    estimated_mm = max(1.0, min(10.0, estimated_mm))

    return {
        "estimated_mm": estimated_mm,
        "avg_height_pixels": round(avg_h_px, 1),
        "confidence": "Estimated",
        "note": "Estimated from visual scan — physical calliper measurement required for statutory proof."
    }

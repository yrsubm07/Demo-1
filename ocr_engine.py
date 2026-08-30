"""
MetrIQ Multi-Backend OCR Engine
Preserves Text, Bounding Boxes [x1, y1, x2, y2], Confidence Scores, and Panel Associations.
"""

from __future__ import annotations

import logging
from typing import Any, Dict, List, Tuple
from PIL import Image

from cv_engine import detect_text_regions

logger = logging.getLogger(__name__)


def extract_ocr_blocks(pil_image: Image.Image, panel_name: str = "Front Panel") -> Tuple[str, List[Dict[str, Any]], str]:
    """
    Extract text and bounding boxes from image using available OCR engines.
    Returns (full_text, blocks_list, engine_name).
    """
    blocks = []
    full_text = ""
    engine_used = ""

    # Attempt 1: PyTesseract OCR
    try:
        import pytesseract
        data = pytesseract.image_to_data(pil_image, output_type=pytesseract.Output.DICT)
        full_text = pytesseract.image_to_string(pil_image).strip()

        n_boxes = len(data["text"])
        for i in range(n_boxes):
            text_str = data["text"][i].strip()
            conf = float(data["conf"][i])
            if text_str and conf > 0:
                x, y, w, h = data["left"][i], data["top"][i], data["width"][i], data["height"][i]
                blocks.append({
                    "text": text_str,
                    "confidence": round(conf / 100.0, 2),
                    "bbox": [x, y, x + w, y + h],
                    "panel": panel_name
                })

        if full_text:
            return full_text, blocks, "PyTesseract OCR Engine"
    except Exception as e:
        logger.debug(f"PyTesseract unavailable or failed: {e}")

    # Attempt 2: EasyOCR
    try:
        import easyocr
        import numpy as np
        reader = easyocr.Reader(["en"], gpu=False)
        img_np = np.array(pil_image.convert("RGB"))
        results = reader.readtext(img_np)

        text_lines = []
        for bbox, text_str, conf in results:
            if text_str.strip():
                text_lines.append(text_str)
                pts = [[int(pt[0]), int(pt[1])] for pt in bbox]
                x1 = min(p[0] for p in pts)
                y1 = min(p[1] for p in pts)
                x2 = max(p[0] for p in pts)
                y2 = max(p[1] for p in pts)
                blocks.append({
                    "text": text_str,
                    "confidence": round(float(conf), 2),
                    "bbox": [x1, y1, x2, y2],
                    "panel": panel_name
                })

        full_text = "\n".join(text_lines).strip()
        if full_text:
            return full_text, blocks, "EasyOCR Engine"
    except Exception as e:
        logger.debug(f"EasyOCR unavailable or failed: {e}")

    # Fallback: Computer Vision Bounding Box Regions with Fallback Text
    cv_boxes = detect_text_regions(pil_image)
    for idx, (x, y, w, h) in enumerate(cv_boxes[:8]):
        blocks.append({
            "text": f"Region #{idx + 1}",
            "confidence": 0.85,
            "bbox": [x, y, x + w, y + h],
            "panel": panel_name
        })

    return "", blocks, "OCR Engine Unavailable — Manual Verification Mode"

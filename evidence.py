"""
MetrIQ Visual Evidence & Bounding Box Annotation Module
Overlays Color-Coded Statutory Bounding Boxes (PASS: Green, FAIL: Red, REVIEW: Orange) on Package Images.
"""

from __future__ import annotations

from typing import Any, Dict, List, Tuple
from PIL import Image, ImageDraw, ImageFont


def annotate_package_evidence(
    pil_image: Image.Image,
    ocr_blocks: List[Dict[str, Any]],
    checks: List[Dict[str, Any]]
) -> Image.Image:
    """
    Overlay bounding boxes and status labels on package image.
    """
    annotated = pil_image.copy().convert("RGB")
    draw = ImageDraw.Draw(annotated)

    try:
        font = ImageFont.truetype("DejaVuSans-Bold.ttf", 18)
    except Exception:
        font = ImageFont.load_default()

    # Map rule status to color
    rule_status_map = {c["rule_id"]: c["status"] for c in checks}

    for idx, block in enumerate(ocr_blocks):
        bbox = block.get("bbox")
        if not bbox or len(bbox) != 4:
            continue

        x1, y1, x2, y2 = bbox
        text = block.get("text", "")

        # Determine color based on matching keywords or default
        status = "PASS"
        if "mrp" in text.lower() or "price" in text.lower() or "₹" in text:
            status = rule_status_map.get("LM-PC-003", "PASS")
        elif "net" in text.lower() or "g" in text.lower() or "kg" in text.lower():
            status = rule_status_map.get("LM-PC-002", "PASS")
        elif "manufactur" in text.lower() or "packed" in text.lower():
            status = rule_status_map.get("LM-PC-001", "PASS")
        elif "consumer" in text.lower() or "care" in text.lower() or "1800" in text:
            status = rule_status_map.get("LM-PC-004", "PASS")

        if status == "FAIL":
            color = "#B42318"  # Red
            label = "❌ FAIL"
        elif status == "REVIEW":
            color = "#B54708"  # Orange
            label = "⚠️ REVIEW"
        else:
            color = "#027A48"  # Green
            label = "✅ PASS"

        # Draw bounding rectangle with 3px border
        draw.rectangle((x1, y1, x2, y2), outline=color, width=3)
        # Draw background tag for text
        tag_w = min(120, x2 - x1)
        draw.rectangle((x1, max(0, y1 - 22), x1 + tag_w, y1), fill=color)
        draw.text((x1 + 4, max(0, y1 - 20)), label, fill="white", font=font)

    return annotated


def crop_evidence_roi(pil_image: Image.Image, bbox: List[int], padding: int = 15) -> Image.Image:
    """
    Crop specific region of interest (ROI) from image for detail inspection.
    """
    w, h = pil_image.size
    x1 = max(0, bbox[0] - padding)
    y1 = max(0, bbox[1] - padding)
    x2 = min(w, bbox[2] + padding)
    y2 = min(h, bbox[3] + padding)

    return pil_image.crop((x1, y1, x2, y2))

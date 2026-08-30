"""
MetrIQ Product Information Structuring & Multi-Panel Aggregator Engine
Parses raw OCR text across Front, Back, and Side panels into a unified Structured Product Model.
"""

from __future__ import annotations

import re
from typing import Any, Dict, List


def parse_structured_product(
    raw_text: str,
    product_id: str = "PROD-100",
    category: str = "General Packaged Commodity",
    panels_scanned: List[str] = None
) -> Dict[str, Any]:
    """
    Extract structured attributes from raw OCR text.
    """
    text = (raw_text or "").strip()
    if panels_scanned is None:
        panels_scanned = ["Front Panel"]

    # 1. Product Name Extraction
    lines = [line.strip() for line in text.split("\n") if line.strip()]
    product_name = lines[0] if lines else "Packaged Commodity"

    # 2. Manufacturer & Packer Identification
    mfg_match = re.search(
        r"(?:manufactur(?:ed|er)|mfd|packed|pkd|marketed|importer)(?:\s*&\s*(?:packed|manufactured|marketed))?\s*(?:by)?\s*[:\-]?\s*([A-Za-z0-9\s.,&'-]+)",
        text,
        re.I
    )
    manufacturer = ""
    if mfg_match:
        mfg_raw = mfg_match.group(1).strip()
        # Clean leading noise if any
        mfg_clean = re.sub(r"^(?:by|&|and|\:|\-)+\s*", "", mfg_raw, flags=re.I).strip()
        # Split at first newline or common separator
        manufacturer = mfg_clean.split("\n")[0].strip()

    # Address Heuristic
    addr_match = re.search(
        r"(?:plot|street|road|rd\.?|industrial|area|estate|nagar|village|delhi|mumbai|bengaluru|kolkata|chennai|pune|hyderabad|noida|gurugram|\b\d{6}\b)[^\n]*",
        text,
        re.I
    )
    address = addr_match.group(0).strip() if addr_match else ""

    # 3. Net Quantity & Unit Extraction
    qty_match = re.search(
        r"(?:net\s*quantit[yi]|net\s*wt|net\s*weight|contents?)\s*[:\-]?\s*(\d+(?:\.\d+)?)\s*(kg|g|mg|l|ml|mL|L|cm|mm|pcs?|pieces?)\b",
        text,
        re.I
    )
    if qty_match:
        net_qty_str = f"{qty_match.group(1)} {qty_match.group(2)}"
        qty_val = float(qty_match.group(1))
        unit = qty_match.group(2)
    else:
        # Fallback regex
        alt_qty = re.search(r"\b(\d+(?:\.\d+)?)\s*(kg|g|mg|l|ml|L|pcs)\b", text, re.I)
        if alt_qty:
            net_qty_str = f"{alt_qty.group(1)} {alt_qty.group(2)}"
            qty_val = float(alt_qty.group(1))
            unit = alt_qty.group(2)
        else:
            net_qty_str = ""
            qty_val = None
            unit = ""

    # 4. MRP & Tax Statement Extraction
    mrp_match = re.search(
        r"(?:m\.?r\.?p\.?|max(?:imum)?\s+retail\s+price|retail\s+price|₹|rs\.?\s*)\s*[:\-]?\s*(?:₹|rs\.?\s*)?(\d+(?:\.\d{1,2})?)",
        text,
        re.I
    )
    mrp_val = float(mrp_match.group(1)) if mrp_match else None
    mrp_str = f"₹{mrp_val:.2f}" if mrp_val else ""

    tax_inclusive = bool(re.search(r"(?:incl(?:usive)?\s+of\s+all\s+taxes|incl\.?\s+all\s+taxes)", text, re.I))

    # 5. Consumer Care Helpline & Email
    phone_match = re.search(r"(?:1800[-\s]?\d{3}[-\s]?\d{4}|\b\d{10,11}\b)", text)
    email_match = re.search(r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}", text)
    phone = phone_match.group(0) if phone_match else ""
    email = email_match.group(0) if email_match else ""

    consumer_care_parts = []
    if phone:
        consumer_care_parts.append(f"Ph: {phone}")
    if email:
        consumer_care_parts.append(f"Email: {email}")
    consumer_care = " | ".join(consumer_care_parts)

    # 6. Month & Year of Packing / Manufacture
    date_match = re.search(
        r"(?:packed|packing|pkd|manufactured|mfg|mfd)\s*[:\-]?\s*((?:\d{1,2}[/-])?(?:0?[1-9]|1[0-2])[/-]\d{2,4}|(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s*\d{2,4})",
        text,
        re.I
    )
    mfg_date = date_match.group(1).strip() if date_match else ""

    exp_match = re.search(
        r"(?:best\s+before|exp(?:iry)?\s+date|use\s+by)\s*[:\-]?\s*((?:\d{1,2}[/-])?(?:0?[1-9]|1[0-2])[/-]\d{2,4}|\d+\s*months?)",
        text,
        re.I
    )
    exp_date = exp_match.group(1).strip() if exp_match else ""

    # 7. Country of Origin
    origin_match = re.search(
        r"(?:country\s+of\s+origin|made\s+in|product\s+of)\s*[:\-]?\s*([A-Za-z\s]+)",
        text,
        re.I
    )
    origin = origin_match.group(1).strip() if origin_match else ("India" if "India" in text else "")

    # 8. Batch Number
    batch_match = re.search(r"(?:batch|b\.?\s*no|lot)\s*[:\-]?\s*([A-Za-z0-9/-]+)", text, re.I)
    batch_number = batch_match.group(1).strip() if batch_match else ""

    return {
        "product_id": product_id,
        "product_name": product_name,
        "category": category,
        "manufacturer": manufacturer,
        "address": address,
        "net_quantity": net_qty_str,
        "net_quantity_value": qty_val,
        "unit": unit,
        "mrp": mrp_str,
        "mrp_value": mrp_val,
        "mrp_tax_inclusive": tax_inclusive,
        "consumer_care": consumer_care,
        "consumer_care_phone": phone,
        "consumer_care_email": email,
        "mfg_date": mfg_date,
        "exp_date": exp_date,
        "country_of_origin": origin,
        "batch_number": batch_number,
        "raw_text": text,
        "panels_scanned": panels_scanned
    }


def merge_panel_texts(panel_dict: Dict[str, str]) -> str:
    """
    Combine raw OCR texts from multiple panels (Front, Back, Side, Top, Bottom) into a single master string.
    """
    merged_lines = []
    for panel_name, text in panel_dict.items():
        if text.strip():
            merged_lines.append(f"--- {panel_name.upper()} ---")
            merged_lines.append(text.strip())
    return "\n\n".join(merged_lines)

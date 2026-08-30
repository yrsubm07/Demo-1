"""
MetrIQ Legal Rules Engine
Deterministic, Versioned Statutory Evaluation Module for Legal Metrology Rules, 2011.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, Dict, List, Tuple


class RulesEngine:
    def __init__(self, version: str = "v1.0") -> None:
        self.version = version
        dir_name = version.replace(".", "_")
        self.rules_dir = Path(__file__).parent / dir_name
        self.rules_file = self.rules_dir / "rules.json"
        self.meta_file = self.rules_dir / "metadata.json"
        self.rules = self._load_rules()
        self.metadata = self._load_metadata()

    def _load_rules(self) -> List[Dict[str, Any]]:
        if not self.rules_file.exists():
            raise FileNotFoundError(f"Rules corpus not found at {self.rules_file}")
        with open(self.rules_file, "r", encoding="utf-8") as f:
            return json.load(f)

    def _load_metadata(self) -> Dict[str, Any]:
        if not self.meta_file.exists():
            return {"version": self.version}
        with open(self.meta_file, "r", encoding="utf-8") as f:
            return json.load(f)

    def _has_pattern(self, pattern: str, text: str) -> Tuple[bool, str]:
        match = re.search(pattern, text, flags=re.IGNORECASE | re.MULTILINE)
        if match:
            return True, match.group(0).strip()
        return False, ""

    def evaluate(self, extracted_data: Dict[str, Any], raw_text: str = "") -> Dict[str, Any]:
        """
        Evaluate extracted product declarations against versioned statutory rules.
        """
        text = (raw_text or extracted_data.get("raw_text", "")).strip()
        checks = []
        violations = []
        reviews = []

        if not text:
            return {
                "status": "REVIEW",
                "score": 0,
                "checked_count": len(self.rules),
                "checks": [],
                "violations": [{
                    "rule_id": "INPUT-00",
                    "title": "Unusable / Empty Image Scan",
                    "finding": "OCR text extraction yielded no usable label text.",
                    "rule": "INPUT",
                    "legal_source": "General Inspection Standard",
                    "evidence": "No text detected in package photograph.",
                    "confidence": "High",
                    "severity": "CRITICAL",
                    "action": "Capture a clearer image of the principal display panel or manually verify."
                }],
                "rules_version": self.version,
                "metadata": self.metadata
            }

        # Rule 1: LM-PC-001 Manufacturer / Packer / Importer Identity & Address
        identity_ok, identity_snippet = self._has_pattern(
            r"(?:manufactur(?:ed|er)|packed\s+by|mfd\.?\s+by|pkd\.?\s+by|importer|marketed\s+by)", text
        )
        address_ok, address_snippet = self._has_pattern(
            r"(?:address|road|rd\.?|street|plot|area|industrial|estate|nagar|delhi|mumbai|bengaluru|kolkata|chennai|pune|hyderabad|noida|gurugram|\b\d{6}\b)", text
        )

        if identity_ok and address_ok:
            checks.append({
                "rule_id": "LM-PC-001",
                "name": "Manufacturer / Packer / Importer Identity & Address",
                "legal_source": "LM (Packaged Commodities) Rules, 2011 — Rule 6(1)(a)",
                "status": "PASS",
                "detail": f"Identity & address established ({identity_snippet}).",
                "severity": "CRITICAL"
            })
        elif identity_ok and not address_ok:
            checks.append({
                "rule_id": "LM-PC-001",
                "name": "Manufacturer / Packer / Importer Identity & Address",
                "legal_source": "LM (Packaged Commodities) Rules, 2011 — Rule 6(1)(a)",
                "status": "REVIEW",
                "detail": "Identity keyword present, but postal address/PIN code could not be fully verified.",
                "severity": "CRITICAL"
            })
            reviews.append({
                "rule_id": "LM-PC-001",
                "title": "Address Details Incomplete",
                "finding": "Manufacturer/Packer identity found, but address is missing PIN code or city details.",
                "rule": "LM-PC-001",
                "legal_source": "Rule 6(1)(a)",
                "evidence": f"Found: '{identity_snippet}' but missing standard address pattern.",
                "confidence": "Medium",
                "severity": "CRITICAL",
                "action": "Inspect full package panel for physical address and PIN code."
            })
        else:
            checks.append({
                "rule_id": "LM-PC-001",
                "name": "Manufacturer / Packer / Importer Identity & Address",
                "legal_source": "LM (Packaged Commodities) Rules, 2011 — Rule 6(1)(a)",
                "status": "FAIL",
                "detail": "No recognizable manufacturer, packer, or importer declaration found.",
                "severity": "CRITICAL"
            })
            violations.append({
                "rule_id": "LM-PC-001",
                "title": "Missing Manufacturer / Packer / Importer Identity",
                "finding": "Mandatory declaration of manufacturer/packer/importer name and address is missing or obscured.",
                "rule": "LM-PC-001",
                "legal_source": "Rule 6(1)(a)",
                "evidence": "No identity declaration pattern detected in extracted OCR text.",
                "confidence": "High",
                "severity": "CRITICAL",
                "action": "Inspect package for required Statutory Name & Address declaration."
            })

        # Rule 2: LM-PC-002 Net Quantity
        qty_ok, qty_snippet = self._has_pattern(
            r"(?:net\s*quantit[yi]|net\s*wt|net\s*weight|contents?|net\s*vol(?:ume)?)\s*[:\-]?\s*\d+(?:\.\d+)?\s*(?:kg|g|mg|l|ml|mL|L|cm|mm|pcs?|pieces?)\b", text
        )
        if not qty_ok:
            qty_ok, qty_snippet = self._has_pattern(r"\b\d+(?:\.\d+)?\s*(?:kg|g|ml|L|pcs)\b", text)

        if qty_ok:
            checks.append({
                "rule_id": "LM-PC-002",
                "name": "Standard Net Quantity & Unit",
                "legal_source": "LM (Packaged Commodities) Rules, 2011 — Rule 6(1)(b) & Rule 11",
                "status": "PASS",
                "detail": f"Net quantity declaration detected ({qty_snippet}).",
                "severity": "CRITICAL"
            })
        else:
            checks.append({
                "rule_id": "LM-PC-002",
                "name": "Standard Net Quantity & Unit",
                "legal_source": "LM (Packaged Commodities) Rules, 2011 — Rule 6(1)(b) & Rule 11",
                "status": "FAIL",
                "detail": "Net quantity declaration with standard unit missing or unreadable.",
                "severity": "CRITICAL"
            })
            violations.append({
                "rule_id": "LM-PC-002",
                "title": "Missing Net Quantity Declaration",
                "finding": "No clear numeric net quantity declaration with legal metric unit was found on the principal display panel.",
                "rule": "LM-PC-002",
                "legal_source": "Rule 6(1)(b)",
                "evidence": "Net quantity regex search failed.",
                "confidence": "High",
                "severity": "CRITICAL",
                "action": "Verify net quantity declaration on the Principal Display Panel."
            })

        # Rule 3: LM-PC-003 MRP & Tax Declaration
        mrp_ok, mrp_snippet = self._has_pattern(
            r"(?:m\.?r\.?p\.?|max(?:imum)?\s+retail\s+price|retail\s+price|₹|rs\.?\s*)\s*[:\-]?\s*(?:₹|rs\.?\s*)?\d+(?:\.\d{1,2})?", text
        )
        tax_ok, tax_snippet = self._has_pattern(
            r"(?:incl(?:usive)?\s+of\s+all\s+taxes|incl\.?\s+all\s+taxes|inclusive\s+taxes)", text
        )

        if mrp_ok and tax_ok:
            checks.append({
                "rule_id": "LM-PC-003",
                "name": "MRP & Inclusive of All Taxes Statement",
                "legal_source": "LM (Packaged Commodities) Rules, 2011 — Rule 6(1)(e)",
                "status": "PASS",
                "detail": f"MRP & Tax statement validated ({mrp_snippet} {tax_snippet}).",
                "severity": "CRITICAL"
            })
        elif mrp_ok and not tax_ok:
            checks.append({
                "rule_id": "LM-PC-003",
                "name": "MRP & Inclusive of All Taxes Statement",
                "legal_source": "LM (Packaged Commodities) Rules, 2011 — Rule 6(1)(e)",
                "status": "FAIL",
                "detail": f"MRP detected ({mrp_snippet}), but mandatory 'Inclusive of all taxes' statement is missing.",
                "severity": "CRITICAL"
            })
            violations.append({
                "rule_id": "LM-PC-003",
                "title": "Missing Tax Statement in MRP Declaration",
                "finding": "MRP numeric value is declared, but mandatory clause 'Inclusive of all taxes' is missing.",
                "rule": "LM-PC-003",
                "legal_source": "Rule 6(1)(e)",
                "evidence": f"Found MRP: '{mrp_snippet}', but missing 'inclusive of all taxes'.",
                "confidence": "High",
                "severity": "CRITICAL",
                "action": "Issue compliance notice for non-compliant MRP format."
            })
        else:
            checks.append({
                "rule_id": "LM-PC-003",
                "name": "MRP & Inclusive of All Taxes Statement",
                "legal_source": "LM (Packaged Commodities) Rules, 2011 — Rule 6(1)(e)",
                "status": "FAIL",
                "detail": "Maximum Retail Price (MRP) declaration missing.",
                "severity": "CRITICAL"
            })
            violations.append({
                "rule_id": "LM-PC-003",
                "title": "Missing Maximum Retail Price (MRP)",
                "finding": "No Maximum Retail Price (MRP) declaration detected in Rupee currency.",
                "rule": "LM-PC-003",
                "legal_source": "Rule 6(1)(e)",
                "evidence": "MRP regex search failed.",
                "confidence": "High",
                "severity": "CRITICAL",
                "action": "Physically check price panel for missing MRP."
            })

        # Rule 4: LM-PC-004 Consumer Care Contact Information
        cc_keyword, cc_snippet = self._has_pattern(
            r"(?:consumer\s*care|customer\s*care|helpline|consumer\s*cell|complaints?|toll\s*free)", text
        )
        cc_contact, contact_snippet = self._has_pattern(
            r"(?:\b\d{10,11}\b|1800[-\s]?\d{3}[-\s]?\d{4}|[\w.+-]+@[\w.-]+\.[A-Za-z]{2,})", text
        )

        if cc_keyword and cc_contact:
            checks.append({
                "rule_id": "LM-PC-004",
                "name": "Consumer Care Helpline & Email Contact",
                "legal_source": "LM (Packaged Commodities) Rules, 2011 — Rule 6(1)(ea)",
                "status": "PASS",
                "detail": f"Consumer care contact established ({cc_snippet} | {contact_snippet}).",
                "severity": "HIGH"
            })
        elif cc_keyword or cc_contact:
            checks.append({
                "rule_id": "LM-PC-004",
                "name": "Consumer Care Helpline & Email Contact",
                "legal_source": "LM (Packaged Commodities) Rules, 2011 — Rule 6(1)(ea)",
                "status": "REVIEW",
                "detail": "Consumer care header or phone/email present, but contact details incomplete.",
                "severity": "HIGH"
            })
            reviews.append({
                "rule_id": "LM-PC-004",
                "title": "Incomplete Consumer Care Details",
                "finding": "Partial consumer care declaration found, but missing phone number or valid email address.",
                "rule": "LM-PC-004",
                "legal_source": "Rule 6(1)(ea)",
                "evidence": f"Found: '{cc_snippet or contact_snippet}'",
                "confidence": "Medium",
                "severity": "HIGH",
                "action": "Verify consumer care section on physical package."
            })
        else:
            checks.append({
                "rule_id": "LM-PC-004",
                "name": "Consumer Care Helpline & Email Contact",
                "legal_source": "LM (Packaged Commodities) Rules, 2011 — Rule 6(1)(ea)",
                "status": "FAIL",
                "detail": "Consumer care contact details missing.",
                "severity": "HIGH"
            })
            violations.append({
                "rule_id": "LM-PC-004",
                "title": "Missing Consumer Care Contact Details",
                "finding": "No consumer care helpline phone number or email address declaration found.",
                "rule": "LM-PC-004",
                "legal_source": "Rule 6(1)(ea)",
                "evidence": "Consumer care regex search failed.",
                "confidence": "High",
                "severity": "HIGH",
                "action": "Flag package for consumer grievance compliance failure."
            })

        # Rule 5: LM-PC-005 Month & Year of Manufacture/Packing
        date_ok, date_snippet = self._has_pattern(
            r"(?:packed|packing|pkd|manufactured|mfg|mfd|date\s+of\s+pkg)\s*[:\-]?\s*(?:\d{1,2}[/-])?(?:0?[1-9]|1[0-2])[/-]\d{2,4}", text
        )
        if not date_ok:
            date_ok, date_snippet = self._has_pattern(
                r"(?:packed|mfg|pkd)\s*[:\-]?\s*(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s*\d{2,4}", text
            )

        if date_ok:
            checks.append({
                "rule_id": "LM-PC-005",
                "name": "Month & Year of Manufacture / Packing",
                "legal_source": "LM (Packaged Commodities) Rules, 2011 — Rule 6(1)(d)",
                "status": "PASS",
                "detail": f"Date declaration validated ({date_snippet}).",
                "severity": "HIGH"
            })
        else:
            checks.append({
                "rule_id": "LM-PC-005",
                "name": "Month & Year of Manufacture / Packing",
                "legal_source": "LM (Packaged Commodities) Rules, 2011 — Rule 6(1)(d)",
                "status": "FAIL",
                "detail": "Month and year of manufacture/packing declaration missing or invalid format.",
                "severity": "HIGH"
            })
            violations.append({
                "rule_id": "LM-PC-005",
                "title": "Missing / Invalid Packing Date Declaration",
                "finding": "Mandatory Month & Year of manufacture or packing is not clearly declared.",
                "rule": "LM-PC-005",
                "legal_source": "Rule 6(1)(d)",
                "evidence": "Date regex search failed.",
                "confidence": "High",
                "severity": "HIGH",
                "action": "Check batch stamp panel for date legibility."
            })

        # Rule 6: LM-PC-006 Country of Origin
        origin_ok, origin_snippet = self._has_pattern(
            r"(?:country\s+of\s+origin|made\s+in|product\s+of)\s*[:\-]?\s*([A-Za-z\s]+)", text
        )
        category = extracted_data.get("category", "")
        is_imported = "imported" in category.lower() or "imported" in text.lower()

        if origin_ok:
            checks.append({
                "rule_id": "LM-PC-006",
                "name": "Country of Origin Declaration",
                "legal_source": "LM (Packaged Commodities) Rules, 2011 — Rule 6(1)(f)",
                "status": "PASS",
                "detail": f"Country of origin declared ({origin_snippet}).",
                "severity": "MEDIUM"
            })
        elif is_imported:
            checks.append({
                "rule_id": "LM-PC-006",
                "name": "Country of Origin Declaration",
                "legal_source": "LM (Packaged Commodities) Rules, 2011 — Rule 6(1)(f)",
                "status": "FAIL",
                "detail": "Imported commodity missing mandatory Country of Origin declaration.",
                "severity": "HIGH"
            })
            violations.append({
                "rule_id": "LM-PC-006",
                "title": "Missing Country of Origin on Imported Commodity",
                "finding": "Imported packaged commodity is missing country of origin statement.",
                "rule": "LM-PC-006",
                "legal_source": "Rule 6(1)(f)",
                "evidence": "Origin regex search failed.",
                "confidence": "High",
                "severity": "HIGH",
                "action": "Verify import documents and customs clearance declaration."
            })
        else:
            checks.append({
                "rule_id": "LM-PC-006",
                "name": "Country of Origin Declaration",
                "legal_source": "LM (Packaged Commodities) Rules, 2011 — Rule 6(1)(f)",
                "status": "REVIEW",
                "detail": "Origin statement not explicitly stated (Domestic product context assumed).",
                "severity": "MEDIUM"
            })

        # Rule 7: LM-PC-007 Font Height & Readability Standard
        cv_font_height = extracted_data.get("cv_font_height_mm", None)
        if cv_font_height is not None:
            if cv_font_height >= 1.5:
                checks.append({
                    "rule_id": "LM-PC-007",
                    "name": "Font Height & Readability Standard",
                    "legal_source": "LM (Packaged Commodities) Rules, 2011 — Rule 9",
                    "status": "PASS",
                    "detail": f"Estimated font character height is ~{cv_font_height:.1f} mm (>= 1.5 mm threshold).",
                    "severity": "MEDIUM"
                })
            else:
                checks.append({
                    "rule_id": "LM-PC-007",
                    "name": "Font Height & Readability Standard",
                    "legal_source": "LM (Packaged Commodities) Rules, 2011 — Rule 9",
                    "status": "REVIEW",
                    "detail": f"Estimated font height (~{cv_font_height:.1f} mm) may be below 1.5 mm minimum. Physical verification required.",
                    "severity": "MEDIUM"
                })
                reviews.append({
                    "rule_id": "LM-PC-007",
                    "title": "Potentially Small Declaration Font Size",
                    "finding": f"Visual character height estimate is {cv_font_height:.1f} mm. Physical calliper verification required.",
                    "rule": "LM-PC-007",
                    "legal_source": "Rule 9 Schedule II",
                    "evidence": "Pixel-to-mm ratio estimated from image.",
                    "confidence": "Low",
                    "severity": "MEDIUM",
                    "action": "Measure character height physically on the package using a calibrated rule."
                })
        else:
            checks.append({
                "rule_id": "LM-PC-007",
                "name": "Font Height & Readability Standard",
                "legal_source": "LM (Packaged Commodities) Rules, 2011 — Rule 9",
                "status": "REVIEW",
                "detail": "Font height estimated from visual scan. Physical calibration recommended.",
                "severity": "MEDIUM"
            })

        # Calculate Compliance Score & Overall Status
        passed_count = sum(1 for c in checks if c["status"] == "PASS")
        total_checks = len(checks)
        score = round((passed_count / total_checks) * 100) if total_checks > 0 else 0

        all_violations = violations + reviews
        if violations:
            status = "NON-COMPLIANT"
        elif reviews:
            status = "REVIEW"
        else:
            status = "COMPLIANT"

        return {
            "status": status,
            "score": score,
            "checked_count": total_checks,
            "passed_count": passed_count,
            "failed_count": len(violations),
            "review_count": len(reviews),
            "checks": checks,
            "violations": all_violations,
            "rules_version": self.version,
            "metadata": self.metadata
        }


def get_default_engine() -> RulesEngine:
    return RulesEngine("v1.0")

"""
MetrIQ E-Commerce Listing Scanner & Mismatch Detector
Compares E-Commerce Product Listings against Physical Package Declarations.
"""

from __future__ import annotations

from typing import Any, Dict, List


def compare_listing_vs_package(
    listing_data: Dict[str, Any],
    package_data: Dict[str, Any]
) -> Dict[str, Any]:
    """
    Compare e-commerce listing attributes against physical scanned package declarations.
    """
    mismatches = []

    # 1. MRP Mismatch Check
    list_mrp = listing_data.get("mrp_value")
    pkg_mrp = package_data.get("mrp_value")

    if list_mrp and pkg_mrp:
        if abs(list_mrp - pkg_mrp) > 0.5:
            mismatches.append({
                "field": "Maximum Retail Price (MRP)",
                "severity": "CRITICAL",
                "listing_value": f"₹{list_mrp:.2f}",
                "package_value": f"₹{pkg_mrp:.2f}",
                "description": f"Price Mismatch: E-commerce listing MRP (₹{list_mrp:.2f}) differs from physical package MRP (₹{pkg_mrp:.2f}). Selling above package MRP violates Rule 18.",
                "legal_rule": "LM (Packaged Commodities) Rules, 2011 — Rule 18(2)"
            })

    # 2. Net Quantity Mismatch Check
    list_qty = listing_data.get("net_quantity", "").strip().lower()
    pkg_qty = package_data.get("net_quantity", "").strip().lower()

    if list_qty and pkg_qty and list_qty != pkg_qty:
        mismatches.append({
            "field": "Net Quantity",
            "severity": "CRITICAL",
            "listing_value": listing_data.get("net_quantity"),
            "package_value": package_data.get("net_quantity"),
            "description": f"Quantity Mismatch: Listing claims '{listing_data.get('net_quantity')}', but physical package declares '{package_data.get('net_quantity')}'.",
            "legal_rule": "LM (Packaged Commodities) Rules, 2011 — Rule 6(1)(b)"
        })

    # 3. Country of Origin Mismatch Check
    list_origin = listing_data.get("country_of_origin", "").strip().lower()
    pkg_origin = package_data.get("country_of_origin", "").strip().lower()

    if list_origin and pkg_origin and list_origin != pkg_origin:
        mismatches.append({
            "field": "Country of Origin",
            "severity": "HIGH",
            "listing_value": listing_data.get("country_of_origin"),
            "package_value": package_data.get("country_of_origin"),
            "description": f"Origin Mismatch: Listing states '{listing_data.get('country_of_origin')}', whereas physical package declares '{package_data.get('country_of_origin')}'.",
            "legal_rule": "LM (Packaged Commodities) Rules, 2011 — Rule 6(1)(f)"
        })

    # 4. Manufacturer Mismatch Check
    list_mfg = listing_data.get("manufacturer", "").strip().lower()
    pkg_mfg = package_data.get("manufacturer", "").strip().lower()

    if list_mfg and pkg_mfg and list_mfg not in pkg_mfg and pkg_mfg not in list_mfg:
        mismatches.append({
            "field": "Manufacturer / Packer Identity",
            "severity": "MEDIUM",
            "listing_value": listing_data.get("manufacturer"),
            "package_value": package_data.get("manufacturer"),
            "description": f"Manufacturer Mismatch: Listing advertises '{listing_data.get('manufacturer')}', but physical package indicates '{package_data.get('manufacturer')}'.",
            "legal_rule": "LM (Packaged Commodities) Rules, 2011 — Rule 6(1)(a)"
        })

    has_mismatch = len(mismatches) > 0
    status = "MISMATCH DETECTED" if has_mismatch else "MATCHED"

    return {
        "status": status,
        "has_mismatch": has_mismatch,
        "mismatch_count": len(mismatches),
        "mismatches": mismatches,
        "listing_data": listing_data,
        "package_data": package_data
    }

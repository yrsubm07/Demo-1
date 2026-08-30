# MetrIQ 🇮🇳 — AI-Assisted Legal Metrology Inspection Intelligence Platform

> **"From Package Scan to Evidence-Based Compliance."**

An institutional enforcement platform built for **SIH 2026 Problem Statement 26034**: checking compliance of packaged commodities under the **Legal Metrology (Packaged Commodities) Rules, 2011** by scanning products, images, and labels.

**Organization:** Department of Consumer Affairs (DoCA), Ministry of Consumer Affairs, Food & Public Distribution.  
**Category:** Software | **Theme:** Miscellaneous

---

## 🇮🇳 Executive Summary & Philosophy

Packaged commodities sold across India (in retail stores, supermarkets, e-commerce platforms, and local markets) are required to carry mandatory statutory declarations under the **Legal Metrology Act, 2009** and **Legal Metrology (Packaged Commodities) Rules, 2011**. Manual inspection is slow, labour-intensive, difficult to scale, and hard to audit historically.

### Core Philosophy
MetrIQ is designed around a transparent, auditable enforcement philosophy:
1. **AI extracts evidence** (OCR text, bounding box coordinates, image quality scores).
2. **Computer Vision analyzes visual properties** (blur, glare, font height estimation, panel layout).
3. **A deterministic rules engine evaluates requirements** (`LM-PC-001` through `LM-PC-007`).
4. **The system produces explainable findings** backed by visual bounding boxes.
5. **The authorized Legal Metrology Inspector makes the final statutory ruling.**

---

## 🚀 Key Features

- **Government-Grade Institutional Interface**: Designed using India-inspired deep navy (`#0B1F3A`), white surface, flag green, alert saffron, and clean statutory card layouts.
- **Multi-Backend OCR Engine**: Supports PyTesseract, EasyOCR, and synthetic offline demo fallback with bounding box `[x1, y1, x2, y2]` preservation.
- **OpenCV Computer Vision Quality Assessment**: Calculates Laplacian variance blur score, glare ratio, resolution check, and estimated font character height.
- **Versioned Deterministic Rules Engine (`v1.0`)**: Evaluates mandatory declarations:
  - `LM-PC-001`: Manufacturer / Packer / Importer Identity & Address
  - `LM-PC-002`: Standard Net Quantity & Metric Unit Representation
  - `LM-PC-003`: MRP & Mandatory "Inclusive of all taxes" Statement
  - `LM-PC-004`: Consumer Care Helpline & Email Contact Information
  - `LM-PC-005`: Month & Year of Manufacture / Packing Format
  - `LM-PC-006`: Country of Origin (Mandatory for Imported Goods)
  - `LM-PC-007`: Font Height & Principal Display Panel Readability
- **E-Commerce Marketplace Scanner**: Compares online product listings against physical scanned package declarations to flag price gouging, underweight delivery, or origin mismatches under Rule 18.
- **Visual Evidence Bounding Box Annotator**: Overlays color-coded bounding boxes on package photographs (**Green**: PASS, **Red**: FAIL, **Orange**: REVIEW).
- **Statutory PDF Inspection Report Generator**: Produces official Department of Consumer Affairs PDF inspection certificates via ReportLab.
- **Persistent SQLite Enforcement Database**: Stores historical inspection logs, brand enforcement intelligence, repeat offender tracking, and audit trails.
- **Role-Based Access Control (RBAC)**: Supports `ADMIN`, `INSPECTOR`, `SUPERVISOR`, and `AUDITOR` permissions.
- **100% Offline Demo Mode**: Built-in synthetic compliant and non-compliant test packages requiring zero external API keys.

---

## 🏗️ System Architecture

```text
Product Photograph / Label Scan
            ↓
┌────────────────────────────────────────────────────────┐
│ OpenCV Computer Vision Module                          │
│ • Blur Score (Laplacian Var) • Glare • Font Height     │
└────────────────────────────────────────────────────────┘
            ↓
┌────────────────────────────────────────────────────────┐
│ Multi-Backend OCR Engine                               │
│ • Preserves Bounding Boxes [x1,y1,x2,y2] & Confidence  │
└────────────────────────────────────────────────────────┘
            ↓
┌────────────────────────────────────────────────────────┐
│ Structured Product Information Extractor                │
│ • Parses Name, Manufacturer, Net Qty, MRP, Dates, etc. │
└────────────────────────────────────────────────────────┘
            ↓
┌────────────────────────────────────────────────────────┐
│ Versioned Legal Rules Engine (rules/v1_0/rules.json)   │
│ • Deterministic LM-PC-001..007 Statutory Logic         │
└────────────────────────────────────────────────────────┘
            ↓
┌────────────────────────────────────────────────────────┐
│ Statutory Compliance Verdict                           │
│ • COMPLIANT / NON-COMPLIANT / REVIEW REQUIRED          │
│ • Bounding Box Visual Evidence + PDF Report Generator  │
└────────────────────────────────────────────────────────┘
            ↓
SQLite Persistent Database & Audit Trail Repository
```

---

## 📂 Repository Directory Structure

```text
Demo-1/
├── app.py                      # Main Streamlit enforcement portal & workflow
├── config.py                   # Theme palette, CSS styles, status badges & constants
├── database.py                 # SQLite persistent storage (Inspections, Products, Audit Logs, RBAC)
├── demo_data.py                # Synthetic demo package image generator (Compliant & Non-Compliant)
├── cv_engine.py                # OpenCV quality check, blur/glare, font height estimation
├── ocr_engine.py               # OCR engine (Tesseract/EasyOCR with synthetic fallback & bbox preservation)
├── extraction_engine.py        # Structured product model & multi-panel aggregator
├── ecommerce_engine.py         # E-Commerce listing scanner & listing-vs-package mismatch detector
├── evidence.py                 # Visual evidence engine & color-coded bounding box annotator
├── report_generator.py         # Statutory PDF inspection report generator (ReportLab)
├── rbac.py                     # Role-based access control (ADMIN, INSPECTOR, SUPERVISOR, AUDITOR)
├── audit_logger.py             # Inspector action audit logger
├── rules/
│   ├── rules_engine.py         # Deterministic rules evaluation module
│   └── v1_0/
│       ├── rules.json          # Statutory rules corpus under LM-PC Rules, 2011
│       └── metadata.json       # Legal KB metadata & official citations
├── tests/
│   ├── test_rules.py           # Unit tests for rules engine
│   ├── test_extraction.py      # Unit tests for structured extraction
│   ├── test_cv.py              # Unit tests for computer vision
│   └── test_ecommerce.py       # Unit tests for e-commerce scanner
├── requirements.txt            # Python dependencies
├── README.md                   # Complete system documentation
├── AGENTS.md                   # AI-agent handoff rules
└── .env.example                # Environment variables template
```

---

## ⚡ Quick Start & Running Locally

### Prerequisites
- Python 3.9+ installed on Windows, macOS, or Linux.

### Windows PowerShell Setup

```powershell
# 1. Clone repository
git clone https://github.com/yrsubm07/Demo-1.git
cd Demo-1

# 2. Create virtual environment
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run unit test suite
python -m unittest discover -s tests -p "test_*.py"

# 5. Launch MetrIQ enforcement portal
streamlit run app.py
```

Then open `http://localhost:8501` in your browser.

---

## 🎬 2-Minute Judge Demo Flow

1. Open **MetrIQ Enforcement Portal** at `http://localhost:8501`.
2. Navigate to **🔍 New Inspection Desk**.
3. Click **🇮🇳 Run COMPLIANT Demo Scan**.
4. View **Computer Vision Quality Check** (Score: 100/100, Verdict: EXCELLENT).
5. Click **Evaluate Statutory Compliance →**.
6. Observe:
   - Status: **COMPLIANT** (Score: **100%**).
   - All 7 statutory rules pass.
   - Green bounding boxes overlay on package image.
7. Click **⚠️ Run NON-COMPLIANT Demo Scan (Violations)**.
8. Click **Evaluate Statutory Compliance →**.
9. Observe:
   - Status: **NON-COMPLIANT** (4 Critical Violations).
   - Red bounding box highlights missing "Inclusive of all taxes" clause, missing manufacturer address PIN code, invalid date format, and missing consumer helpline.
10. Click **📄 Download Official PDF Inspection Certificate** to verify report generation.
11. Navigate to **🛒 E-Commerce Scanner** and click **Run Mismatch Scanner →** to showcase online listing vs physical package discrepancy detection.
12. Navigate to **🗂️ Inspection History** to demonstrate persistent SQLite storage.

---

## ⚖️ Legal Disclaimer & Safety Boundary

MetrIQ is an **AI-assisted compliance screening tool** designed to support Legal Metrology Officers. It extracts evidence and highlights potential non-compliance under the Legal Metrology (Packaged Commodities) Rules, 2011. Final statutory determinations, compound notices, or legal enforcement proceedings must be authorized by an appointed Legal Metrology Inspector.

---

## 🧪 Testing

Run the automated test suite:

```bash
python -m unittest discover -s tests -p "test_*.py"
```

All 6 core tests verify:
- Rules engine evaluation (COMPLIANT, NON-COMPLIANT, REVIEW).
- Structured product information parsing.
- OpenCV image quality scoring.
- E-commerce listing mismatch detection.

---

## 📄 License & Attribution

Built for **SIH 2026 Problem Statement 26034** — Department of Consumer Affairs (DoCA), Ministry of Consumer Affairs, Food & Public Distribution.
"""
MetrIQ Statutory Inspection PDF Report Generator
Generates Official Department of Consumer Affairs (DoCA) Legal Metrology Inspection Certificates using ReportLab.
"""

from __future__ import annotations

import io
from datetime import datetime
from typing import Any, Dict

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.platypus import (
    HRFlowable,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)


def generate_pdf_report(inspection_data: Dict[str, Any]) -> bytes:
    """
    Generate an official statutory PDF inspection report bytes.
    """
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        rightMargin=36,
        leftMargin=36,
        topMargin=36,
        bottomMargin=36
    )

    styles = getSampleStyleSheet()

    # Custom Typography Styles
    title_style = ParagraphStyle(
        "GovTitle",
        parent=styles["Heading1"],
        fontName="Helvetica-Bold",
        fontSize=18,
        leading=22,
        textColor=colors.HexColor("#0B1F3A"),
        alignment=1
    )

    subtitle_style = ParagraphStyle(
        "GovSubtitle",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=11,
        leading=14,
        textColor=colors.HexColor("#12466F"),
        alignment=1
    )

    heading_style = ParagraphStyle(
        "GovSectionHeading",
        parent=styles["Heading2"],
        fontName="Helvetica-Bold",
        fontSize=12,
        leading=16,
        textColor=colors.HexColor("#0B1F3A"),
        spaceBefore=12,
        spaceAfter=6
    )

    body_style = ParagraphStyle(
        "GovBody",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=9,
        leading=12,
        textColor=colors.HexColor("#172033")
    )

    badge_pass = ParagraphStyle("PassBadge", parent=body_style, fontName="Helvetica-Bold", textColor=colors.HexColor("#087443"))
    badge_fail = ParagraphStyle("FailBadge", parent=body_style, fontName="Helvetica-Bold", textColor=colors.HexColor("#B42318"))
    badge_review = ParagraphStyle("ReviewBadge", parent=body_style, fontName="Helvetica-Bold", textColor=colors.HexColor("#B54708"))

    story = []

    # 1. Header Banner
    story.append(Paragraph("GOVERNMENT OF INDIA", subtitle_style))
    story.append(Paragraph("MINISTRY OF CONSUMER AFFAIRS, FOOD & PUBLIC DISTRIBUTION", subtitle_style))
    story.append(Paragraph("DEPARTMENT OF CONSUMER AFFAIRS — LEGAL METROLOGY DIVISION", title_style))
    story.append(Spacer(1, 4))
    story.append(Paragraph("<b>MetrIQ Statutory Inspection & Compliance Report</b>", subtitle_style))
    story.append(Spacer(1, 8))
    story.append(HRFlowable(width="100%", thickness=2, color=colors.HexColor("#FF9933"), spaceAfter=12))

    # 2. Inspection Metadata Table
    meta_data = [
        [
            Paragraph(f"<b>Inspection ID:</b> {inspection_data.get('inspection_id', 'N/A')}", body_style),
            Paragraph(f"<b>Date & Time:</b> {inspection_data.get('timestamp', datetime.now().isoformat())}", body_style)
        ],
        [
            Paragraph(f"<b>Inspector Name:</b> {inspection_data.get('inspector', 'N/A')}", body_style),
            Paragraph(f"<b>Location / Circle:</b> {inspection_data.get('location', 'N/A')}", body_style)
        ],
        [
            Paragraph(f"<b>Product / SKU ID:</b> {inspection_data.get('product_id', 'N/A')}", body_style),
            Paragraph(f"<b>Category:</b> {inspection_data.get('category', 'N/A')}", body_style)
        ]
    ]

    meta_table = Table(meta_data, colWidths=[270, 270])
    meta_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor("#F4F6F9")),
        ('BOX', (0, 0), (-1, -1), 1, colors.HexColor("#E5EAF0")),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#E5EAF0")),
        ('PADDING', (0, 0), (-1, -1), 6),
    ]))
    story.append(meta_table)
    story.append(Spacer(1, 12))

    # 3. Overall Screening Summary Box
    status = inspection_data.get("status", "REVIEW")
    score = inspection_data.get("score", 0)
    violations = inspection_data.get("violations", [])

    status_color = colors.HexColor("#087443") if status == "COMPLIANT" else colors.HexColor("#B42318") if status == "NON-COMPLIANT" else colors.HexColor("#B54708")

    summary_text = f"<b>STATUTORY COMPLIANCE DETERMINATION: <font color='{status_color.hexval()}'>{status}</font></b> | Screening Score: <b>{score}/100</b>"
    story.append(Paragraph(summary_text, heading_style))
    story.append(Spacer(1, 6))

    # 4. Declaration Matrix Table
    story.append(Paragraph("Statutory Declaration Compliance Matrix", heading_style))

    checks = inspection_data.get("checks", [])
    matrix_rows = [[
        Paragraph("<b>Rule ID</b>", body_style),
        Paragraph("<b>Statutory Requirement</b>", body_style),
        Paragraph("<b>Status</b>", body_style),
        Paragraph("<b>Finding Detail</b>", body_style)
    ]]

    for c in checks:
        st = c.get("status", "REVIEW")
        st_style = badge_pass if st == "PASS" else badge_fail if st == "FAIL" else badge_review
        matrix_rows.append([
            Paragraph(c.get("rule_id", "N/A"), body_style),
            Paragraph(c.get("name", "N/A"), body_style),
            Paragraph(st, st_style),
            Paragraph(c.get("detail", "N/A"), body_style)
        ])

    matrix_table = Table(matrix_rows, colWidths=[70, 160, 70, 240])
    matrix_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#0B1F3A")),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#CCCCCC")),
        ('PADDING', (0, 0), (-1, -1), 5),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
    ]))
    story.append(matrix_table)
    story.append(Spacer(1, 14))

    # 5. Non-Compliance Findings & Action Section
    if violations:
        story.append(Paragraph("Evidence-Backed Non-Compliance Findings", heading_style))
        for idx, v in enumerate(violations, 1):
            finding_text = f"<b>{idx}. {v.get('title', 'Violation')}</b> [Rule: <code>{v.get('rule', 'N/A')}</code>]<br/>" \
                           f"<b>Finding:</b> {v.get('finding', 'N/A')}<br/>" \
                           f"<b>Evidence:</b> {v.get('evidence', 'N/A')}<br/>" \
                           f"<b>Recommended Inspector Action:</b> {v.get('action', 'N/A')}"
            story.append(Paragraph(finding_text, body_style))
            story.append(Spacer(1, 6))

    story.append(Spacer(1, 16))

    # 6. Legal Disclaimer & Inspector Verification Signature Block
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#CCCCCC"), spaceAfter=10))

    disclaimer = "<i>Legal Disclaimer: MetrIQ is an AI-assisted compliance screening tool under Legal Metrology (Packaged Commodities) Rules, 2011. " \
                 "Screening findings provide automated evidence extraction. Statutory rulings, compound notices, or legal enforcement proceedings " \
                 "must be authorized by an appointed Legal Metrology Officer.</i>"
    story.append(Paragraph(disclaimer, body_style))
    story.append(Spacer(1, 20))

    # Signature Block Table
    sig_data = [
        [
            Paragraph("<b>Generated By:</b> MetrIQ Enforcement Platform v1.0", body_style),
            Paragraph("<b>Verified By (Inspector Signature):</b>", body_style)
        ],
        [
            Paragraph(f"<b>Rules Corpus KB:</b> {inspection_data.get('rules_version', 'v1.0')}", body_style),
            Paragraph("_______________________________________", body_style)
        ]
    ]
    sig_table = Table(sig_data, colWidths=[270, 270])
    sig_table.setStyle(TableStyle([
        ('PADDING', (0, 0), (-1, -1), 4),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
    ]))
    story.append(sig_table)

    doc.build(story)
    pdf_bytes = buffer.getvalue()
    buffer.close()
    return pdf_bytes

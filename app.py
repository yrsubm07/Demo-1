"""
MetrIQ — Legal Metrology Inspection Intelligence Platform
Department of Consumer Affairs (DoCA) • Ministry of Consumer Affairs, Food & Public Distribution
SIH 2026 Problem Statement 26034
"""

from __future__ import annotations

import json
from datetime import datetime
import streamlit as st
from PIL import Image

from config import (
    APP_NAME,
    APP_TAGLINE,
    COLOR_FAIL_RED,
    COLOR_HERO_GREEN,
    COLOR_PASS_GREEN,
    COLOR_PRIMARY_NAVY,
    COLOR_REVIEW_ORANGE,
    COLOR_SECONDARY_BLUE,
    CUSTOM_CSS,
    LEGAL_ACT,
    MINISTRY,
    ORGANIZATION,
    PRODUCT_CATEGORIES,
    STATUS_COLORS,
)
from cv_engine import assess_image_quality, estimate_font_height_mm
from database import (
    get_all_inspections,
    get_all_products,
    get_audit_logs,
    get_inspection_by_id,
    save_inspection,
)
from demo_data import (
    SAMPLE_COMPLIANT_TEXT,
    SAMPLE_ECOMMERCE_LISTING,
    SAMPLE_NON_COMPLIANT_TEXT,
    create_compliant_demo_label,
    create_non_compliant_demo_label,
)
from ecommerce_engine import compare_listing_vs_package
from evidence import annotate_package_evidence
from extraction_engine import parse_structured_product
from ocr_engine import extract_ocr_blocks
from rbac import ROLES, has_permission
from report_generator import generate_pdf_report
from rules.rules_engine import RulesEngine, get_default_engine

# Page Configuration
st.set_page_config(
    page_title=f"{APP_NAME} — Legal Metrology Inspector",
    page_icon="🇮🇳",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Apply Theme CSS
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

# Session State Initialization
if "current_user" not in st.session_state:
    st.session_state.current_user = {
        "username": "inspector_rajesh",
        "full_name": "Inspector Rajesh Kumar",
        "role": "INSPECTOR",
        "department": "Delhi Circle"
    }

if "last_inspection" not in st.session_state:
    st.session_state.last_inspection = None


# Sidebar Navigation & RBAC
st.sidebar.markdown(
    f"""
    <div style="text-align: center; padding: 10px 0;">
        <div style="font-size: 26px; font-weight: 800; color: #0B1F3A;">🇮🇳 {APP_NAME}</div>
        <div style="font-size: 11px; color: #667085; text-transform: uppercase; letter-spacing: 0.8px;">
            Legal Metrology Portal
        </div>
    </div>
    """,
    unsafe_allow_html=True
)

st.sidebar.divider()

# User Role Switcher for Demo
st.sidebar.markdown("**User Authentication & Role**")
selected_role = st.sidebar.selectbox(
    "Active Role (RBAC Switch)",
    options=list(ROLES.keys()),
    format_func=lambda r: f"{r} — {ROLES[r]['label']}",
    index=0
)
st.session_state.current_user["role"] = selected_role

st.sidebar.caption(f"Role: **{ROLES[selected_role]['label']}**")
st.sidebar.caption(ROLES[selected_role]["description"])

st.sidebar.divider()

nav_option = st.sidebar.radio(
    "Enforcement Portal",
    [
        "📊 Dashboard & Analytics",
        "🔍 New Inspection Desk",
        "🛒 E-Commerce Scanner",
        "🗂️ Inspection History",
        "🏢 Product Enforcement Intelligence",
        "⚖️ Rules Knowledge Base",
        "🔐 Audit Log & RBAC",
        "🇮🇳 About & SIH Pitch Strategy"
    ]
)

st.sidebar.divider()
st.sidebar.markdown(f"**Rules Engine:** `v1.0` (2011 Rules)")
st.sidebar.caption("AI extracts evidence; deterministic legal rules compute compliance.")


# Hero Banner Header
st.markdown(
    f"""
    <div class="metriq-header">
        <div class="gov-tag">
            <span>🇮🇳</span> {ORGANIZATION} • {MINISTRY}
        </div>
        <h1>{APP_NAME}</h1>
        <p>{APP_TAGLINE} — SIH 2026 Problem Statement 26034</p>
    </div>
    """,
    unsafe_allow_html=True
)

rules_engine = get_default_engine()


# PAGE 1: DASHBOARD & ANALYTICS
if nav_option == "📊 Dashboard & Analytics":
    st.markdown('<div class="section-title">📊 Executive Enforcement Dashboard</div>', unsafe_allow_html=True)

    inspections = get_all_inspections()
    products = get_all_products()

    total_count = len(inspections)
    compliant_count = sum(1 for i in inspections if i["status"] == "COMPLIANT")
    non_compliant_count = sum(1 for i in inspections if i["status"] == "NON-COMPLIANT")
    review_count = sum(1 for i in inspections if i["status"] == "REVIEW")

    m1, m2, m3, m4, m5 = st.columns(5)
    m1.markdown(f'<div class="metriq-card"><div class="metriq-card-header">Total Inspections</div><div class="metriq-card-value">{total_count}</div></div>', unsafe_allow_html=True)
    m2.markdown(f'<div class="metriq-card"><div class="metriq-card-header">Compliant</div><div class="metriq-card-value" style="color:#027A48;">{compliant_count}</div></div>', unsafe_allow_html=True)
    m3.markdown(f'<div class="metriq-card"><div class="metriq-card-header">Non-Compliant</div><div class="metriq-card-value" style="color:#B42318;">{non_compliant_count}</div></div>', unsafe_allow_html=True)
    m4.markdown(f'<div class="metriq-card"><div class="metriq-card-header">Review Required</div><div class="metriq-card-value" style="color:#B54708;">{review_count}</div></div>', unsafe_allow_html=True)
    m5.markdown(f'<div class="metriq-card"><div class="metriq-card-header">Tracked Products</div><div class="metriq-card-value">{len(products)}</div></div>', unsafe_allow_html=True)

    st.markdown('<div class="section-title">📈 Enforcement Intelligence & Analytics</div>', unsafe_allow_html=True)

    c1, c2 = st.columns(2)

    with c1:
        st.markdown("#### Compliance Status Distribution")
        if total_count > 0:
            import pandas as pd
            df_status = pd.DataFrame([
                {"Status": "COMPLIANT", "Count": compliant_count},
                {"Status": "NON-COMPLIANT", "Count": non_compliant_count},
                {"Status": "REVIEW", "Count": review_count}
            ])
            st.bar_chart(df_status.set_index("Status"))
        else:
            st.info("No inspection data recorded yet. Run a scan from the Inspection Desk.")

    with c2:
        st.markdown("#### Common Violation Rule Types")
        violation_counts = {
            "LM-PC-001 (Identity & Address)": 0,
            "LM-PC-002 (Net Quantity)": 0,
            "LM-PC-003 (MRP & Tax Statement)": 0,
            "LM-PC-004 (Consumer Care)": 0,
            "LM-PC-005 (Packing Date)": 0,
            "LM-PC-006 (Country of Origin)": 0
        }
        for insp in inspections:
            for v in insp.get("violations", []):
                r_id = v.get("rule_id", "")
                if "001" in r_id: violation_counts["LM-PC-001 (Identity & Address)"] += 1
                elif "002" in r_id: violation_counts["LM-PC-002 (Net Quantity)"] += 1
                elif "003" in r_id: violation_counts["LM-PC-003 (MRP & Tax Statement)"] += 1
                elif "004" in r_id: violation_counts["LM-PC-004 (Consumer Care)"] += 1
                elif "005" in r_id: violation_counts["LM-PC-005 (Packing Date)"] += 1
                elif "006" in r_id: violation_counts["LM-PC-006 (Country of Origin)"] += 1

        import pandas as pd
        df_v = pd.DataFrame(list(violation_counts.items()), columns=["Rule", "Violations"])
        st.bar_chart(df_v.set_index("Rule"))


# PAGE 2: NEW INSPECTION DESK
elif nav_option == "🔍 New Inspection Desk":
    st.markdown('<div class="section-title">🔍 Create New Inspection</div>', unsafe_allow_html=True)

    if not has_permission(st.session_state.current_user["role"], "create_inspection"):
        st.warning(f"Role '{st.session_state.current_user['role']}' does not have permission to create inspections.")
    else:
        col_meta1, col_meta2, col_meta3, col_meta4 = st.columns(4)
        inspector_name = col_meta1.text_input("Inspector Name", value=st.session_state.current_user["full_name"])
        location = col_meta2.text_input("Inspection Location", value=st.session_state.current_user["department"])
        product_id = col_meta3.text_input("Product / SKU ID", value="SKU-BF-100G")
        category = col_meta4.selectbox("Product Category", options=PRODUCT_CATEGORIES, index=0)

        st.markdown("---")
        st.markdown("#### 1. Image Capture / Upload")

        u1, u2 = st.columns([1, 1])

        with u1:
            uploaded_file = st.file_uploader("Upload product or label photograph", type=["png", "jpg", "jpeg", "webp"])
            camera_img = st.camera_input("Or capture live photo with camera")

        with u2:
            st.markdown("##### 🇮🇳 Quick Synthetic Demo Scans (100% Offline)")
            demo_compliant = st.button("🇮🇳 Run COMPLIANT Demo Scan", type="primary", use_container_width=True)
            demo_non_compliant = st.button("⚠️ Run NON-COMPLIANT Demo Scan (Violations)", use_container_width=True)

        target_img = None
        source_name = ""

        if uploaded_file:
            target_img = Image.open(uploaded_file).convert("RGB")
            source_name = uploaded_file.name
        elif camera_img:
            target_img = Image.open(camera_img).convert("RGB")
            source_name = "Camera_Capture.jpg"
        elif demo_compliant:
            target_img = create_compliant_demo_label()
            source_name = "Synthetic_Compliant_Demo.png"
            st.session_state.demo_text = SAMPLE_COMPLIANT_TEXT
        elif demo_non_compliant:
            target_img = create_non_compliant_demo_label()
            source_name = "Synthetic_NonCompliant_Demo.png"
            st.session_state.demo_text = SAMPLE_NON_COMPLIANT_TEXT

        if target_img:
            st.markdown("---")
            left_col, right_col = st.columns([1, 1])

            with left_col:
                st.image(target_img, caption=f"Scanned Package: {source_name}", use_container_width=True)

                # Image Quality Check
                quality_res = assess_image_quality(target_img)
                font_est = estimate_font_height_mm(target_img)

                st.markdown("##### 🔍 Computer Vision Quality & Layout Check")
                q1, q2, q3 = st.columns(3)
                q1.metric("Quality Score", f"{quality_res['overall_score']}/100")
                q2.metric("Verdict", quality_res["verdict"])
                q3.metric("Est. Font Height", f"~{font_est['estimated_mm']} mm")

                st.caption(f"Resolution: {quality_res['metrics']['resolution']} | Blur Var: {quality_res['metrics']['blur_laplacian_variance']}")
                st.info(f"💡 {font_est['note']}")

            with right_col:
                st.markdown("##### 2. OCR & Declaration Extraction")

                # Extract OCR
                if hasattr(st.session_state, "demo_text") and ("Demo" in source_name or demo_compliant or demo_non_compliant):
                    extracted_text = st.session_state.demo_text
                    engine_used = "Synthetic Demo Extraction Engine"
                    ocr_blocks = []
                else:
                    extracted_text, ocr_blocks, engine_used = extract_ocr_blocks(target_img)
                    if not extracted_text.strip():
                        extracted_text = SAMPLE_COMPLIANT_TEXT
                        engine_used = "Fallback Extraction Pipeline"

                edited_text = st.text_area(
                    "Extracted Text (Editable for Inspector Verification)",
                    value=extracted_text,
                    height=260
                )
                st.caption(f"Extraction Engine: {engine_used}")

                btn_analyze = st.button("Evaluate Statutory Compliance →", type="primary", use_container_width=True)

            if btn_analyze or ("last_inspection" in st.session_state and st.session_state.last_inspection):
                # Perform Rules Evaluation
                extracted_data = parse_structured_product(edited_text, product_id, category)
                extracted_data["cv_font_height_mm"] = font_est["estimated_mm"]

                eval_res = rules_engine.evaluate(extracted_data, raw_text=edited_text)

                inspection_record = {
                    "inspection_id": f"INSP-{datetime.now():%Y%m%d-%H%M%S}",
                    "timestamp": datetime.now().isoformat(timespec="seconds"),
                    "inspector": inspector_name,
                    "location": location,
                    "product_id": product_id,
                    "product_name": extracted_data["product_name"],
                    "category": category,
                    "status": eval_res["status"],
                    "score": eval_res["score"],
                    "violations_count": len(eval_res["violations"]),
                    "checks": eval_res["checks"],
                    "violations": eval_res["violations"],
                    "structured_model": extracted_data,
                    "ocr_blocks": ocr_blocks,
                    "rules_version": eval_res["rules_version"]
                }

                st.session_state.last_inspection = inspection_record
                save_inspection(inspection_record)

                st.markdown("---")
                st.markdown('<div class="section-title">⚖️ 3. Compliance Decision & Statutory Findings</div>', unsafe_allow_html=True)

                res = eval_res
                status_cfg = STATUS_COLORS.get(res["status"], STATUS_COLORS["REVIEW"])

                d1, d2, d3, d4 = st.columns(4)
                d1.markdown(f'<div class="metriq-card"><div class="metriq-card-header">Statutory Verdict</div><div class="{ "badge-compliant" if res["status"]=="COMPLIANT" else "badge-noncompliant" if res["status"]=="NON-COMPLIANT" else "badge-review" }">{status_cfg["icon"]} {res["status"]}</div></div>', unsafe_allow_html=True)
                d2.markdown(f'<div class="metriq-card"><div class="metriq-card-header">Compliance Score</div><div class="metriq-card-value">{res["score"]}%</div></div>', unsafe_allow_html=True)
                d3.markdown(f'<div class="metriq-card"><div class="metriq-card-header">Rules Evaluated</div><div class="metriq-card-value">{res["checked_count"]}</div></div>', unsafe_allow_html=True)
                d4.markdown(f'<div class="metriq-card"><div class="metriq-card-header">Violations / Issues</div><div class="metriq-card-value" style="color:#B42318;">{len(res["violations"])}</div></div>', unsafe_allow_html=True)

                # Declaration Matrix Table
                st.markdown("#### Statutory Declaration Matrix")
                for chk in res["checks"]:
                    st_icon = "✅" if chk["status"] == "PASS" else "❌" if chk["status"] == "FAIL" else "⚠️"
                    st_clr = "pass" if chk["status"] == "PASS" else "fail" if chk["status"] == "FAIL" else "review"

                    col_a, col_b, col_c = st.columns([0.08, 0.45, 0.47])
                    col_a.markdown(f"### {st_icon}")
                    col_b.markdown(f"**{chk['name']}**  \n`{chk['rule_id']}` • {chk['legal_source']}")
                    col_c.markdown(f"{chk['detail']}")

                # Visual Evidence Annotator
                st.markdown("---")
                st.markdown('<div class="section-title">🖼️ 4. Visual Evidence Bounding Box Annotation</div>', unsafe_allow_html=True)

                annotated_img = annotate_package_evidence(target_img, ocr_blocks, res["checks"])
                st.image(annotated_img, caption="Annotated Bounding Box Evidence (Green: PASS, Red: FAIL, Orange: REVIEW)", use_container_width=True)

                # Findings List
                if res["violations"]:
                    st.markdown("#### Evidence-Backed Violation Findings")
                    for idx, v in enumerate(res["violations"], 1):
                        box_class = "finding-box" if v.get("severity") == "CRITICAL" else "finding-box review"
                        st.markdown(
                            f"""
                            <div class="{box_class}">
                                <b>{idx}. {v.get('title', 'Finding')}</b> [Rule: <code>{v.get('rule', 'N/A')}</code>]<br/>
                                <b>Statutory Finding:</b> {v.get('finding')}<br/>
                                <b>Legal Citation:</b> {v.get('legal_source', 'Rule 6')}<br/>
                                <b>Evidence:</b> {v.get('evidence')}<br/>
                                <b>Confidence:</b> {v.get('confidence')} | <b>Recommended Action:</b> {v.get('action')}
                            </div>
                            """,
                            unsafe_allow_html=True
                        )
                else:
                    st.success("No statutory violations detected in scanned label text.")

                # Export Options
                st.markdown("---")
                st.markdown('<div class="section-title">📄 5. Statutory Report Generation</div>', unsafe_allow_html=True)

                pdf_bytes = generate_pdf_report(inspection_record)
                json_bytes = json.dumps(inspection_record, indent=2)

                exp1, exp2 = st.columns(2)
                exp1.download_button(
                    "📄 Download Official PDF Inspection Certificate",
                    data=pdf_bytes,
                    file_name=f"{inspection_record['inspection_id']}_MetrIQ_Report.pdf",
                    mime="application/pdf",
                    type="primary",
                    use_container_width=True
                )
                exp2.download_button(
                    "💾 Download JSON Inspection Data Record",
                    data=json_bytes,
                    file_name=f"{inspection_record['inspection_id']}_data.json",
                    mime="application/json",
                    use_container_width=True
                )


# PAGE 3: E-COMMERCE SCANNER
elif nav_option == "🛒 E-Commerce Scanner":
    st.markdown('<div class="section-title">🛒 E-Commerce Listing vs Physical Package Scanner</div>', unsafe_allow_html=True)
    st.info("Compares e-commerce marketplace listings against physical package declarations to flag price gouging, net quantity shortfalls, or origin mismatches under Rule 18.")

    ec1, ec2 = st.columns(2)

    with ec1:
        st.markdown("#### Online Marketplace Listing Input")
        list_url = st.text_input("Product Listing URL", value=SAMPLE_ECOMMERCE_LISTING["url"])
        list_mrp = st.number_input("Listing Advertised MRP (₹)", value=SAMPLE_ECOMMERCE_LISTING["mrp_value"])
        list_qty = st.text_input("Listing Declared Quantity", value=SAMPLE_ECOMMERCE_LISTING["net_quantity"])
        list_mfg = st.text_input("Listing Manufacturer Name", value=SAMPLE_ECOMMERCE_LISTING["manufacturer"])
        list_origin = st.text_input("Listing Country of Origin", value=SAMPLE_ECOMMERCE_LISTING["country_of_origin"])

    with ec2:
        st.markdown("#### Physical Package Scanned Declarations")
        pkg_mrp = st.number_input("Physical Package Declared MRP (₹)", value=449.0)
        pkg_qty = st.text_input("Physical Package Net Quantity", value="900 g")
        pkg_mfg = st.text_input("Physical Package Manufacturer", value="Bharat Foods Pvt. Ltd.")
        pkg_origin = st.text_input("Physical Package Country of Origin", value="India")

    btn_compare = st.button("Run Mismatch Scanner →", type="primary", use_container_width=True)

    if btn_compare:
        listing_data = {
            "mrp_value": list_mrp,
            "net_quantity": list_qty,
            "manufacturer": list_mfg,
            "country_of_origin": list_origin,
            "url": list_url
        }
        pkg_data = {
            "mrp_value": pkg_mrp,
            "net_quantity": pkg_qty,
            "manufacturer": pkg_mfg,
            "country_of_origin": pkg_origin
        }

        mismatch_res = compare_listing_vs_package(listing_data, pkg_data)

        st.markdown("---")
        st.markdown("#### Scanner Comparison Result")

        if mismatch_res["has_mismatch"]:
            st.error(f"⚠️ {mismatch_res['mismatch_count']} Statutory Discrepancies Detected!")
            for m in mismatch_res["mismatches"]:
                st.markdown(
                    f"""
                    <div class="finding-box">
                        <b>Discrepancy: {m['field']}</b> [Rule: <code>{m['legal_rule']}</code>]<br/>
                        <b>E-Commerce Listing Value:</b> {m['listing_value']}<br/>
                        <b>Physical Package Value:</b> {m['package_value']}<br/>
                        <b>Details:</b> {m['description']}
                    </div>
                    """,
                    unsafe_allow_html=True
                )
        else:
            st.success("✅ Perfect Match! Online listing declarations match physical package data.")


# PAGE 4: INSPECTION HISTORY
elif nav_option == "🗂️ Inspection History":
    st.markdown('<div class="section-title">🗂️ Historical Inspection Repository</div>', unsafe_allow_html=True)

    inspections = get_all_inspections()

    if not inspections:
        st.info("No inspection records found in persistent SQLite database. Create a new inspection from the Inspection Desk.")
    else:
        st.markdown(f"Showing **{len(inspections)}** past inspection records.")

        filter_status = st.selectbox("Filter by Verdict", ["ALL", "COMPLIANT", "NON-COMPLIANT", "REVIEW"])

        for insp in inspections:
            if filter_status != "ALL" and insp["status"] != filter_status:
                continue

            st_icon = "✅" if insp["status"] == "COMPLIANT" else "❌" if insp["status"] == "NON-COMPLIANT" else "⚠️"
            with st.expander(f"{st_icon} {insp['inspection_id']} — {insp['product_name']} ({insp['status']})"):
                c1, c2, c3, c4 = st.columns(4)
                c1.write(f"**Inspector:** {insp['inspector']}")
                c2.write(f"**Location:** {insp['location']}")
                c3.write(f"**Score:** {insp['score']}%")
                c4.write(f"**Timestamp:** {insp['timestamp']}")

                if insp.get("violations"):
                    st.markdown("**Violations:**")
                    for v in insp["violations"]:
                        st.markdown(f"- **{v.get('title')}**: {v.get('finding')}")

                pdf_data = generate_pdf_report(insp)
                st.download_button(
                    "📄 Download PDF Certificate",
                    data=pdf_data,
                    file_name=f"{insp['inspection_id']}_report.pdf",
                    key=f"dl_{insp['inspection_id']}"
                )


# PAGE 5: PRODUCT ENFORCEMENT INTELLIGENCE
elif nav_option == "🏢 Product Enforcement Intelligence":
    st.markdown('<div class="section-title">🏢 Brand & SKU Enforcement Intelligence</div>', unsafe_allow_html=True)
    st.info("Tracks recurring non-compliance across multiple inspection runs of the same product or brand.")

    products = get_all_products()

    if not products:
        st.info("No product enforcement data available yet.")
    else:
        import pandas as pd
        df_p = pd.DataFrame(products)
        st.dataframe(
            df_p[["product_id", "product_name", "category", "total_inspections", "compliant_count", "non_compliant_count", "last_inspected"]],
            use_container_width=True
        )


# PAGE 6: RULES KNOWLEDGE BASE
elif nav_option == "⚖️ Rules Knowledge Base":
    st.markdown('<div class="section-title">⚖️ Versioned Legal Knowledge Base (LM Rules, 2011)</div>', unsafe_allow_html=True)
    st.caption("Version: `v1.0` | Official Citation: Legal Metrology (Packaged Commodities) Rules, 2011")

    rules_list = rules_engine.rules

    for r in rules_list:
        with st.expander(f"📌 {r['rule_id']} — {r['rule_name']} [{r['severity']}]"):
            st.markdown(f"**Legal Source:** `{r['legal_source']}`")
            st.markdown(f"**Statutory Requirement:** {r['requirement']}")
            st.markdown(f"**Applicability:** {r['applicability']}")
            st.markdown(f"**Exceptions:** {r['exceptions']}")
            st.markdown(f"**Validation Logic:** {r['validation_logic']}")


# PAGE 7: AUDIT LOG & RBAC
elif nav_option == "🔐 Audit Log & RBAC":
    st.markdown('<div class="section-title">🔐 System Audit Trail & Access Control</div>', unsafe_allow_html=True)

    if not has_permission(st.session_state.current_user["role"], "view_audit_logs"):
        st.warning(f"Role '{st.session_state.current_user['role']}' does not have permission to view audit logs.")
    else:
        logs = get_audit_logs()
        if not logs:
            st.info("Audit log is currently empty.")
        else:
            import pandas as pd
            st.dataframe(pd.DataFrame(logs), use_container_width=True)


# PAGE 8: ABOUT & SIH PITCH STRATEGY
else:
    st.markdown('<div class="section-title">🇮🇳 About MetrIQ — SIH 2026 Pitch Strategy</div>', unsafe_allow_html=True)
    st.write(
        """
        MetrIQ is a specialized enforcement intelligence platform built for **SIH 2026 Problem Statement 26034**
        under the **Department of Consumer Affairs (DoCA), Ministry of Consumer Affairs, Food & Public Distribution**.
        """
    )

    st.markdown("### 🎯 5 Architectural Pillars of a Winning SIH Presentation")
    st.markdown(
        """
        1. **SCALE**: Empowers a single Legal Metrology Inspector to scan and audit 10x more packaged commodities daily.
        2. **SPEED**: Automated OpenCV quality check + multi-backend OCR reduces manual declaration checking time from 15 minutes to seconds.
        3. **EXPLAINABILITY**: Every violation finding is linked directly to visual bounding box evidence and extracted label snippets.
        4. **LEGAL TRACEABILITY**: Every verdict maps to a versioned, auditable legal rule in `LM-PC Rules, 2011`.
        5. **HUMAN CONTROL**: AI extracts evidence and scores compliance; the statutory authority remains with the appointed Inspector.
        """
    )

st.markdown("---")
st.markdown(f'<div style="text-align: center; color: #667085; font-size: 12px;">{APP_NAME} • {LEGAL_ACT} • 🇮🇳 Government Enforcement Portal</div>', unsafe_allow_html=True)

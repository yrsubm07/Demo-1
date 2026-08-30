"""
MetrIQ Configuration & Design System Constants
Department of Consumer Affairs (DoCA) • Legal Metrology Inspection Intelligence
"""

APP_NAME = "MetrIQ"
APP_TAGLINE = "From Package Scan to Evidence-Based Compliance"
ORGANIZATION = "Department of Consumer Affairs (DoCA)"
MINISTRY = "Ministry of Consumer Affairs, Food & Public Distribution"
PROBLEM_STATEMENT = "SIH 2026 • PS 26034"
LEGAL_ACT = "Legal Metrology Act, 2009 & Legal Metrology (Packaged Commodities) Rules, 2011"

# Government-Inspired Institutional Palette
COLOR_PRIMARY_NAVY = "#0B1F3A"
COLOR_SECONDARY_BLUE = "#12466F"
COLOR_HERO_GREEN = "#138A4B"
COLOR_PASS_GREEN = "#087443"
COLOR_FAIL_RED = "#B42318"
COLOR_REVIEW_ORANGE = "#B54708"
COLOR_BG = "#F4F6F9"
COLOR_CARD_BG = "#FFFFFF"
COLOR_BORDER = "#E5EAF0"
COLOR_TEXT_MAIN = "#172033"
COLOR_TEXT_MUTED = "#667085"

# Status Badges
STATUS_COLORS = {
    "COMPLIANT": {"bg": "#ECFDF3", "fg": "#027A48", "border": "#ABE5C6", "icon": "✅", "label": "COMPLIANT"},
    "NON-COMPLIANT": {"bg": "#FEF3F2", "fg": "#B42318", "border": "#FECDCA", "icon": "❌", "label": "NON-COMPLIANT"},
    "REVIEW": {"bg": "#FFFAEB", "fg": "#B54708", "border": "#FEDF89", "icon": "⚠️", "label": "REVIEW REQUIRED"}
}

# Product Categories
PRODUCT_CATEGORIES = [
    "Food & Beverages (FSSAI Regulated)",
    "Personal Care & Cosmetics",
    "Household & Cleaning Products",
    "Electronics & Appliances",
    "Textiles & Apparel",
    "General Packaged Commodity",
    "Imported Consumer Goods"
]

# Custom CSS Theme
CUSTOM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', system-ui, -apple-system, sans-serif;
}

.stApp {
    background-color: #F4F6F9;
    color: #172033;
}

/* Custom Header Banner */
.metriq-header {
    background: linear-gradient(135deg, #0B1F3A 0%, #12466F 60%, #138A4B 100%);
    padding: 24px 32px;
    border-radius: 16px;
    color: white;
    margin-bottom: 24px;
    box-shadow: 0 8px 24px rgba(11, 31, 58, 0.15);
    border-bottom: 4px solid #FF9933;
}

.metriq-header .gov-tag {
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 1.2px;
    text-transform: uppercase;
    color: #FFD1A3;
    display: flex;
    align-items: center;
    gap: 8px;
    margin-bottom: 6px;
}

.metriq-header h1 {
    margin: 0;
    font-size: 32px;
    font-weight: 800;
    letter-spacing: -0.5px;
}

.metriq-header p {
    margin: 6px 0 0 0;
    color: #E2E8F0;
    font-size: 14px;
}

/* Cards & Containers */
.metriq-card {
    background: white;
    border: 1px solid #E5EAF0;
    border-radius: 12px;
    padding: 20px;
    margin-bottom: 16px;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.02);
}

.metriq-card-header {
    font-size: 14px;
    font-weight: 700;
    color: #667085;
    text-transform: uppercase;
    letter-spacing: 0.5px;
    margin-bottom: 8px;
}

.metriq-card-value {
    font-size: 28px;
    font-weight: 800;
    color: #172033;
}

/* Status Badges */
.badge-compliant {
    background-color: #ECFDF3;
    color: #027A48;
    border: 1px solid #ABE5C6;
    padding: 4px 12px;
    border-radius: 20px;
    font-weight: 700;
    font-size: 13px;
    display: inline-block;
}

.badge-noncompliant {
    background-color: #FEF3F2;
    color: #B42318;
    border: 1px solid #FECDCA;
    padding: 4px 12px;
    border-radius: 20px;
    font-weight: 700;
    font-size: 13px;
    display: inline-block;
}

.badge-review {
    background-color: #FFFAEB;
    color: #B54708;
    border: 1px solid #FEDF89;
    padding: 4px 12px;
    border-radius: 20px;
    font-weight: 700;
    font-size: 13px;
    display: inline-block;
}

/* Finding / Violation Box */
.finding-box {
    border-left: 4px solid #B42318;
    background: #FFFAFA;
    border-top: 1px solid #FECDCA;
    border-right: 1px solid #FECDCA;
    border-bottom: 1px solid #FECDCA;
    border-radius: 8px;
    padding: 16px;
    margin-bottom: 12px;
}

.finding-box.review {
    border-left-color: #B54708;
    background: #FFFDF5;
    border-color: #FEDF89;
}

.finding-box.pass {
    border-left-color: #027A48;
    background: #F6FEF9;
    border-color: #ABE5C6;
}

.section-title {
    font-size: 18px;
    font-weight: 700;
    color: #0B1F3A;
    margin: 20px 0 12px 0;
    display: flex;
    align-items: center;
    gap: 8px;
}
</style>
"""

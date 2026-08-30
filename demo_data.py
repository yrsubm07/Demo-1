"""
MetrIQ Synthetic Demo Data & Package Image Generator
Provides 100% Offline Synthetic Demonstration Packages (Compliant, Non-Compliant, and E-Commerce Mismatches).
"""

from __future__ import annotations

from PIL import Image, ImageDraw, ImageFont


def create_compliant_demo_label() -> Image.Image:
    """Generate synthetic image for a fully COMPLIANT product label."""
    img = Image.new("RGB", (1200, 780), "#FFFFFF")
    d = ImageDraw.Draw(img)

    try:
        title_f = ImageFont.truetype("DejaVuSans-Bold.ttf", 46)
        sub_f = ImageFont.truetype("DejaVuSans-Bold.ttf", 28)
        body_f = ImageFont.truetype("DejaVuSans.ttf", 24)
        small_f = ImageFont.truetype("DejaVuSans.ttf", 19)
    except Exception:
        title_f = sub_f = body_f = small_f = ImageFont.load_default()

    # Tricolor Header Line
    d.rectangle((0, 0, 1200, 16), fill="#FF9933")
    d.rectangle((0, 16, 1200, 32), fill="#FFFFFF")
    d.rectangle((0, 32, 1200, 48), fill="#138A4B")

    # Product Text Lines
    lines = [
        ("BHARAT NATURAL FOODS", title_f, 55, 80, "#0B1F3A"),
        ("Premium Whole Wheat Biscuits", sub_f, 58, 150, "#12466F"),
        ("NET QUANTITY: 100 g", body_f, 58, 215, "#172033"),
        ("MRP ₹50.00 (INCLUSIVE OF ALL TAXES)", body_f, 58, 270, "#172033"),
        ("Manufactured & Packed by: Bharat Foods Pvt. Ltd.", body_f, 58, 330, "#172033"),
        ("Plot 18, Industrial Area, New Delhi - 110020", small_f, 58, 370, "#475467"),
        ("Consumer Care: 1800-123-4567 | care@bharatfoods.in", small_f, 58, 420, "#475467"),
        ("Packed: 06/2026   Best Before: 06/2027", small_f, 58, 465, "#475467"),
        ("Country of Origin: India", small_f, 58, 510, "#475467"),
    ]

    for text, font, x, y, color in lines:
        d.text((x, y), text, fill=color, font=font)

    # Highlight MRP box
    d.text((820, 200), "₹50", fill="#B42318", font=title_f)
    d.rectangle((790, 185, 1100, 285), outline="#B42318", width=4)

    d.text((750, 680), "🇮🇳 DEMO LABEL — COMPLIANT SAMPLE PRODUCT", fill="#667085", font=small_f)
    return img


def create_non_compliant_demo_label() -> Image.Image:
    """Generate synthetic image for a NON-COMPLIANT product label (with controlled violations)."""
    img = Image.new("RGB", (1200, 780), "#FFFDF5")
    d = ImageDraw.Draw(img)

    try:
        title_f = ImageFont.truetype("DejaVuSans-Bold.ttf", 46)
        sub_f = ImageFont.truetype("DejaVuSans-Bold.ttf", 28)
        body_f = ImageFont.truetype("DejaVuSans.ttf", 24)
        small_f = ImageFont.truetype("DejaVuSans.ttf", 19)
    except Exception:
        title_f = sub_f = body_f = small_f = ImageFont.load_default()

    # Red Top Border warning flag
    d.rectangle((0, 0, 1200, 24), fill="#B42318")

    # Intentional Non-Compliant Declarations:
    # 1. MRP missing "inclusive of all taxes" clause
    # 2. Manufacturer missing full address & PIN code
    # 3. Packing date missing month format
    # 4. Consumer Care missing helpline phone & email
    lines = [
        ("ROYAL SPICE ORGANIC", title_f, 55, 80, "#9A3412"),
        ("Pure Turmeric Powder", sub_f, 58, 150, "#B45309"),
        ("NET QUANTITY: 250 g", body_f, 58, 215, "#172033"),
        ("MRP Rs 120.00", body_f, 58, 270, "#B42318"),  # Violation: Missing tax statement
        ("Manufactured by: Royal Spice Foods", body_f, 58, 330, "#172033"),  # Violation: Missing address & PIN
        ("Consumer Care: Support Cell", small_f, 58, 390, "#475467"),  # Violation: Missing phone & email
        ("Packed: 2026", small_f, 58, 435, "#475467"),  # Violation: Missing Month format
    ]

    for text, font, x, y, color in lines:
        d.text((x, y), text, fill=color, font=font)

    # Highlight MRP box missing tax clause
    d.rectangle((790, 240, 1120, 310), outline="#B42318", width=4)
    d.text((800, 255), "NO TAX STAMP", fill="#B42318", font=sub_f)

    d.text((700, 680), "⚠️ DEMO LABEL — NON-COMPLIANT SAMPLE (VIOLATIONS ENCODED)", fill="#B42318", font=small_f)
    return img


SAMPLE_COMPLIANT_TEXT = """BHARAT NATURAL FOODS
Premium Whole Wheat Biscuits
NET QUANTITY: 100 g
MRP ₹50.00 (INCLUSIVE OF ALL TAXES)
Manufactured & Packed by: Bharat Foods Pvt. Ltd.
Plot 18, Industrial Area, New Delhi - 110020
Consumer Care: 1800-123-4567 | care@bharatfoods.in
Packed: 06/2026   Best Before: 06/2027
Country of Origin: India"""


SAMPLE_NON_COMPLIANT_TEXT = """ROYAL SPICE ORGANIC
Pure Turmeric Powder
NET QUANTITY: 250 g
MRP Rs 120.00
Manufactured by: Royal Spice Foods
Consumer Care: Support Cell
Packed: 2026"""


SAMPLE_ECOMMERCE_LISTING = {
    "title": "Bharat Natural Premium Whole Wheat Biscuits - Mega Pack",
    "mrp_value": 499.0,
    "selling_price": 399.0,
    "net_quantity": "1.0 kg",
    "manufacturer": "Global Foods Ltd",
    "country_of_origin": "Imported",
    "url": "https://example-mart.in/product/biscuits-1kg-mega"
}

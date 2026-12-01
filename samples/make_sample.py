"""Build a sample SnapDoc session and report without capturing anything.

Draws 5 fake screens of a made-up "Demo Shop" with Pillow, saves them as a
normal SnapDoc session (session.json, current format) with a few Box/Highlight
marks, and exports sample_report.docx and sample_report.pdf.

Run from the repo root after `pip install -e ".[dev]"`:   python samples/make_sample.py
You can open samples/demo_session in the app with Open Session.

(scripts/make_sample_report.py is the smaller CI smoke-test version.)
"""

from __future__ import annotations

import shutil
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from snapdoc.document import Document
from snapdoc.export import export
from snapdoc.imaging.annotations import Box, Highlight
from snapdoc.model import ReportSettings

HERE = Path(__file__).resolve().parent

SESSION = HERE / "demo_session"
W, H = 1280, 800
BLUE, GREY, DARK, GREEN = (37, 99, 235), (229, 231, 235), (31, 41, 55), (22, 163, 74)


def font(size: int):
    for name in ("DejaVuSans.ttf", "Arial.ttf", "arial.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    return ImageFont.load_default(size)


def frame(url: str, heading: str) -> tuple[Image.Image, ImageDraw.ImageDraw]:
    """A blank 'browser window' with an address bar and the shop header."""
    img = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 44], fill=GREY)
    d.rounded_rectangle([80, 8, W - 80, 36], 12, fill="white")
    d.text((96, 12), url, fill=(75, 85, 99), font=font(16))
    d.rectangle([0, 44, W, 110], fill=BLUE)
    d.text((40, 60), "Demo Shop", fill="white", font=font(30))
    d.text((W - 160, 66), "Cart", fill="white", font=font(20))
    d.text((40, 140), heading, fill=DARK, font=font(34))
    return img, d


def button(d, x, y, label, color=BLUE, w=220):
    d.rounded_rectangle([x, y, x + w, y + 52], 10, fill=color)
    d.text((x + 24, y + 13), label, fill="white", font=font(20))


def product_card(d, x, y, name, price):
    d.rounded_rectangle([x, y, x + 260, y + 300], 12, outline=GREY, width=2)
    d.rectangle([x + 20, y + 20, x + 240, y + 180], fill=(219, 234, 254))
    d.text((x + 20, y + 200), name, fill=DARK, font=font(20))
    d.text((x + 20, y + 235), price, fill=(75, 85, 99), font=font(18))


def screens() -> list[tuple[Image.Image, str]]:
    out = []
    img, d = frame("https://demo-shop.example/", "Welcome to Demo Shop")
    for i, (n, p) in enumerate([("Blue Mug", "$12.00"), ("Red Mug", "$12.00"), ("Teapot", "$29.00")]):
        product_card(d, 40 + i * 300, 220, n, p)
    out.append((img, "Open the Demo Shop home page"))

    img, d = frame("https://demo-shop.example/product/blue-mug", "Blue Mug")
    d.rectangle([40, 210, 540, 640], fill=(219, 234, 254))
    d.text((600, 220), "$12.00", fill=DARK, font=font(30))
    d.text((600, 280), "A sturdy ceramic mug. 350 ml.", fill=(75, 85, 99), font=font(20))
    d.text((600, 340), "Quantity:  1", fill=DARK, font=font(20))
    button(d, 600, 400, "Add to cart")
    out.append((img, "Open the Blue Mug product page and click Add to cart"))

    img, d = frame("https://demo-shop.example/cart", "Your cart (1 item)")
    d.rectangle([40, 220, W - 40, 300], outline=GREY, width=2)
    d.text((60, 245), "Blue Mug   x1", fill=DARK, font=font(22))
    d.text((W - 200, 245), "$12.00", fill=DARK, font=font(22))
    d.text((W - 300, 340), "Total:  $12.00", fill=DARK, font=font(26))
    button(d, W - 300, 400, "Checkout")
    out.append((img, "Cart shows 1 Blue Mug, total $12.00"))

    img, d = frame("https://demo-shop.example/checkout", "Checkout")
    for i, label in enumerate(
        ["Name:  Test User", "Address:  1 Example Street", "Card:  4111 **** **** 1111 (test card)"]
    ):
        d.rounded_rectangle([40, 220 + i * 80, 760, 280 + i * 80], 8, outline=GREY, width=2)
        d.text((60, 236 + i * 80), label, fill=DARK, font=font(20))
    button(d, 40, 480, "Place order", GREEN)
    out.append((img, "Fill in test checkout details and click Place order"))

    img, d = frame("https://demo-shop.example/order/DEMO-0001", "Thank you!")
    d.ellipse([40, 220, 140, 320], fill=GREEN)
    d.text((70, 245), "✓", fill="white", font=font(44))
    d.text((170, 240), "Order DEMO-0001 is confirmed.", fill=DARK, font=font(26))
    d.text(
        (170, 290), "Expected result: confirmation page with order number.", fill=(75, 85, 99), font=font(20)
    )
    out.append((img, "Confirmation page shows order number DEMO-0001"))
    return out


# Marks to show off the markup tools: step index -> annotations (screenshot pixels).
MARKS = {
    1: [Box(590, 390, 240, 72)],  # "Add to cart" button
    2: [Highlight(W - 310, 332, 260, 44)],  # cart total
    4: [Box(160, 225, 520, 105, color="#16A34A")],  # confirmation message
}


def main():
    shutil.rmtree(SESSION, ignore_errors=True)  # rebuild from scratch so output is repeatable
    settings = ReportSettings(
        title="Demo Shop: add item to cart",
        tester="Sample Tester",
        environment="Demo build / sample data",
        description="Sample report generated by samples/make_sample.py (no real site, no personal data).",
        footer_text="Sample – not real test evidence",
        watermark_on=True,
        watermark_text="SAMPLE",
    )
    SESSION.mkdir(parents=True)
    doc = Document(SESSION, settings)
    for i, (img, caption) in enumerate(screens()):
        step = doc.add_image(img, caption)
        step.captured_at = f"2026-01-15 10:0{i + 1}:00"
        step.annotations = list(MARKS.get(i, []))
    doc.save()
    for kind in ("docx", "pdf"):
        export(kind, doc.steps, settings, str(HERE / f"sample_report.{kind}"))
    print(f"Wrote {SESSION / 'session.json'}, sample_report.docx and sample_report.pdf in {HERE}")


if __name__ == "__main__":
    main()

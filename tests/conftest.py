"""Shared test fixtures. pytest loads this file automatically before the tests.

A *fixture* is a function that prepares something a test needs (sample images,
a temp folder...). A test asks for it just by naming it as an argument.
"""

from __future__ import annotations

import os

# Must be set before Qt is imported anywhere: run Qt without a real screen.
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

from snapdoc.model import ReportSettings, Step  # noqa: E402


def make_screenshot(path, size=(1600, 900), label="", color=(70, 120, 200)):
    """A fake screenshot: coloured title bar, some 'text' lines, and a label."""
    img = Image.new("RGB", size, "white")
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, size[0], 60), fill=color)
    for i in range(8):
        y = 100 + i * 50
        d.rectangle((40, y, 40 + (i * 97) % 900 + 300, y + 18), fill=(200, 205, 215))
    if label:
        d.text((50, 20), label, fill="white")
    img.save(path)
    return path


@pytest.fixture
def make_png(tmp_path):
    """Factory fixture: call make_png("name.png", size=...) to create an image file."""

    def _make(name="shot.png", size=(1600, 900), **kw):
        return str(make_screenshot(tmp_path / name, size=size, **kw))

    return _make


@pytest.fixture
def sample_steps(make_png):
    return [
        Step(make_png("01.png", label="Login"), "Open the login page", "2026-01-01 10:00:00"),
        Step(make_png("02.png", size=(800, 2400), label="Tall"), "Scroll the results", "2026-01-01 10:01:00"),
        Step(make_png("03.png", label="Done"), "", "2026-01-01 10:02:00"),
    ]


@pytest.fixture
def settings():
    return ReportSettings(
        title="Checkout flow",
        tester="Sam Tester",
        environment="Chrome / Staging",
        header_text="ACME QA",
        footer_text="Internal use",
        watermark_text="WMTEST",
    )

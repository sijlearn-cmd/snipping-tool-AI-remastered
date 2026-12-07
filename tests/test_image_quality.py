"""Image quality presets: shrink, quantize, prepare files, estimate sizes."""

import random

from PIL import Image, ImageDraw

from snapdoc.export import image_quality as iq
from snapdoc.model import IMAGE_QUALITY_IDS


def _screenshot(size=(2560, 1440), seed=0):
    """A UI-like picture: flat panels, some text-ish lines, a gradient strip."""
    rnd = random.Random(seed)
    img = Image.new("RGB", size, (240, 240, 245))
    d = ImageDraw.Draw(img)
    w, h = size
    d.rectangle((0, 0, w, h // 12), fill=(30, 60, 120))
    for _ in range(60):
        x, y = rnd.randrange(w - 400), rnd.randrange(h // 10, h - 20)
        d.rectangle((x, y, x + rnd.randrange(50, 400), y + 8), fill=(rnd.randrange(80), 0, 0))
    for x in range(w):
        d.line((x, h - 40, x, h), fill=(x * 255 // w, 100, 200 - x * 200 // w))
    # Real screenshots carry anti-aliasing and soft shadows: add faint noise so PNG can't compress it away.
    noise = Image.effect_noise(size, 6).convert("RGB")
    return Image.blend(img, noise, 0.04)


def _set(tmp_path, n=7):
    paths = []
    for i in range(n):
        p = tmp_path / f"s{i}.png"
        _screenshot(seed=i).save(p)
        paths.append(p)
    return paths


def test_registry_order_and_default():
    assert list(iq.QUALITIES) == ["original", "high", "compact", "standard"]
    assert [q.label for q in iq.QUALITIES.values()] == [
        "Original",
        "High",
        "Full size, compact",
        "Standard (recommended)",
    ]
    assert iq.DEFAULT_QUALITY == "standard"
    assert iq.QUALITIES["high"].max_size == (1600, 2200) and iq.QUALITIES["high"].colours is None
    assert iq.QUALITIES["compact"].max_size is None and iq.QUALITIES["compact"].colours == 256
    assert iq.QUALITIES["original"].max_size is None and iq.QUALITIES["original"].colours is None


def test_standard_fits_and_quantizes():
    out = iq.shrink_image(_screenshot(), "standard")
    assert out.size == (1600, 900)
    assert out.mode == "P"
    assert len(out.getcolors(256) or []) <= 256


def test_high_is_rgb_and_compact_keeps_size():
    assert iq.shrink_image(_screenshot(), "high").mode == "RGB"
    out = iq.shrink_image(_screenshot((800, 600)), "compact")
    assert out.size == (800, 600) and out.mode == "P"


def test_never_enlarges():
    for q in ("high", "standard"):
        assert iq.shrink_image(_screenshot((800, 600)), q).size == (800, 600)


def test_original_returns_same_path(tmp_path):
    p = _set(tmp_path, 1)[0]
    assert iq.prepare_file(p, "original", tmp_path / "work") == p


def test_prepare_file_leaves_source_unchanged(tmp_path):
    p = _set(tmp_path, 1)[0]
    before = p.read_bytes()
    work = tmp_path / "work"
    out = iq.prepare_file(p, "standard", work)
    assert out != p and out.parent == work and out.suffix == ".png"
    assert p.read_bytes() == before
    with Image.open(out) as im:
        assert im.size == (1600, 900)


def test_standard_is_under_quarter_of_original(tmp_path):
    paths = _set(tmp_path)
    work = tmp_path / "work"
    original = sum(p.stat().st_size for p in paths)
    standard = sum(iq.prepare_file(p, "standard", work).stat().st_size for p in paths)
    assert standard <= original * 0.25


def test_estimate_is_close(tmp_path):
    paths = _set(tmp_path)
    work = tmp_path / "work"
    assert iq.estimate_bytes(paths, "original") == sum(p.stat().st_size for p in paths)
    real = sum(iq.prepare_file(p, "standard", work).stat().st_size for p in paths)
    est = iq.estimate_bytes(paths, "standard", sample=3)
    assert abs(est - real) <= 0.4 * real


def test_ids_match_model_tuple():
    assert tuple(iq.QUALITIES) == IMAGE_QUALITY_IDS

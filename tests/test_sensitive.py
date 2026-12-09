import pytest

from snapdoc.ocr_types import TextBox
from snapdoc.sensitive import DETECTORS, find_sensitive


def kinds_of(text):
    return [f.kind for f in find_sensitive([TextBox(text, 0, 0, len(text) * 10, 20)])]


def test_email():
    assert kinds_of("jane.doe@example.co.uk") == ["email"]


def test_card_luhn():
    assert kinds_of("4111 1111 1111 1111") == ["card"]
    assert kinds_of("4111 1111 1111 1112") == []


def test_iban_mod97():
    assert kinds_of("GB82 WEST 1234 5698 7654 32") == ["iban"]
    assert "iban" not in kinds_of("GB82 WEST 1234 5698 7654 33")


@pytest.mark.parametrize("text", ["+44 20 7946 0958", "(555) 123-4567"])
def test_phone(text):
    assert kinds_of(text) == ["phone"]


@pytest.mark.parametrize("text", ["2026-12-09", "12:45:30", "v1.32.0", "1920 x 1080"])
def test_not_phone(text):
    assert kinds_of(text) == []


def test_ipv4():
    assert kinds_of("192.168.1.20") == ["ipv4"]
    assert kinds_of("999.1.1.1") == []


def test_jwt():
    tok = "eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiIxMjMifQ.abc_DEF-123"
    assert kinds_of(tok) == ["jwt"]


@pytest.mark.parametrize(
    "key",
    [
        "AKIAIOSFODNN7EXAMPLE",
        "ghp_" + "a1B2c3D4e5" * 3 + "a1B2c3",
        "sk-" + "a1B2c3D4" * 4,
        "xoxb-123456789012-abcDEF123456",
    ],
)
def test_api_keys(key):
    assert kinds_of(key) == ["api_key"]


def test_two_in_one_box():
    text = "a@x.com and b@y.com"
    f = find_sensitive([TextBox(text, 0, 0, 190, 20)])
    assert [i.text for i in f] == ["a@x.com", "b@y.com"]
    assert f[0].x < f[1].x


def test_same_email_in_two_boxes():
    boxes = [TextBox("a@x.com", 0, 0, 70, 20), TextBox("a@x.com", 0, 100, 70, 20)]
    f = find_sensitive(boxes)
    assert [(i.y, i.x >= 0, i.x + i.w <= 70) for i in f] == [(0, True, True), (100, True, True)]


def test_kinds_filter():
    boxes = [TextBox("a@x.com 192.168.1.20", 0, 0, 200, 20)]
    assert [f.kind for f in find_sensitive(boxes, kinds=["email"])] == ["email"]
    with pytest.raises(ValueError):
        find_sensitive(boxes, kinds=["nope"])


def test_registry_order():
    assert [d.id for d in DETECTORS] == ["email", "card", "iban", "phone", "ipv4", "jwt", "api_key"]

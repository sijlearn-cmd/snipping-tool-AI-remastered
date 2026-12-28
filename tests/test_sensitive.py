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
    assert [d.id for d in DETECTORS] == [
        "password",
        "bearer",
        "aws_secret",
        "email",
        "ipv6",
        "card",
        "iban",
        "ssn",
        "phone",
        "ipv4",
        "jwt",
        "api_key",
    ]


def found(text):
    boxes = [TextBox(text, 0, 0, len(text) * 10, 20)]
    return [(f.kind, f.text) for f in find_sensitive(boxes)]


@pytest.mark.parametrize(
    ("text", "value"),
    [
        ("password=hunter2", "hunter2"),
        ("Password: Tr0ub4dor&3", "Tr0ub4dor&3"),
        ("pwd: s3cret!", "s3cret!"),
        ('"password": "two words"', "two words"),
        ("NewPassword = a@b.com!", "a@b.com!"),
    ],
)
def test_password_value_without_label(text, value):
    assert found(text) == [("password", value)]
    (f,) = find_sensitive([TextBox(text, 0, 0, len(text) * 10, 20)])
    assert f.x > 0


# Made-up keys, built by joining so secret scanners don't flag this file.
AWS_SECRET = "wJalrXUtnFEMI" + "/K7MDENG/" + "bPxRfiCYEXAMPLEKEY"
STRIPE = "sk_" + "live_" + "a1B2c3D4" * 3
BEARER = "a1B2c3D4" * 4


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("Authorization: Bearer " + BEARER, ("bearer", BEARER)),
        (STRIPE, ("api_key", STRIPE)),
        (AWS_SECRET, ("aws_secret", AWS_SECRET)),
        ("aws_secret_access_key=" + AWS_SECRET, ("aws_secret", AWS_SECRET)),
    ],
)
def test_tokens_and_keys(text, expected):
    assert found(text) == [expected]


@pytest.mark.parametrize(
    "text",
    [
        "Bearer authentication",
        "0123456789abcdef0123456789abcdef01234567",  # commit id
        "src/snapdoc/export/templates/defaults/v2",  # path
        "Users/Bob/Docs/Test2/Src/App/Main/Ab/Cde",  # path, mixed case
    ],
)
def test_not_a_key(text):
    assert found(text) == []


@pytest.mark.parametrize(
    "address",
    [
        "2001:0db8:85a3:0000:0000:8a2e:0370:7334",
        "2001:db8::8a2e:370:7334",
        "fe80::1",
        "::1",
        "::ffff:192.168.0.1",
    ],
)
def test_ipv6(address):
    assert found("IP " + address + ".") == [("ipv6", address)]


@pytest.mark.parametrize("text", ["12:30:45", "00:1A:2B:3C:4D:5E", "std::string", "a :: b"])
def test_not_ipv6(text):
    assert found(text) == []


@pytest.mark.parametrize(
    "text",
    [
        "Order 20261228001",
        "Build 1234567",
        "Order no. 20261228001",
        "Build #1234567",
        "Ticket ID: 20261228001",
    ],
)
def test_reference_number_is_not_a_phone(text):
    assert found(text) == []


@pytest.mark.parametrize("text", ["Call 07946095800", "Order line +44 20 7946 0958"])
def test_phone_still_found_in_a_sentence(text):
    assert [k for k, _ in found(text)] == ["phone"]


def test_us_social_security_number():
    (f,) = find_sensitive([TextBox("123-45-6789", 0, 0, 110, 20)])
    assert (f.kind, f.label) == ("ssn", "US Social Security number")

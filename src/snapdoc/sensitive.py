"""Find sensitive text (emails, card numbers, secrets...) in recognised text boxes.

Pure logic: no Qt, no OCR engine, nothing is saved. Detectors are data (`DETECTORS`);
add one by adding a line.
"""

from __future__ import annotations

import ipaddress
import re
from collections.abc import Callable, Iterable
from dataclasses import dataclass

from snapdoc.ocr_types import TextBox


@dataclass(frozen=True)
class Detector:
    id: str
    label: str
    pattern: re.Pattern[str]
    check: Callable[[str], bool] | None = None
    # A match of digits only is dropped when the text before it matches this.
    not_after: re.Pattern[str] | None = None


@dataclass(frozen=True)
class Finding:
    kind: str
    label: str
    text: str
    x: int
    y: int
    w: int
    h: int


def _digits(s: str) -> str:
    return "".join(c for c in s if c.isdigit())


def _luhn(s: str) -> bool:
    d = [int(c) for c in _digits(s)]
    if not 13 <= len(d) <= 19:
        return False
    total = 0
    for i, n in enumerate(reversed(d)):
        if i % 2:
            n *= 2
            if n > 9:
                n -= 9
        total += n
    return total % 10 == 0


def _iban(s: str) -> bool:
    raw = re.sub(r"\s", "", s)
    if not 15 <= len(raw) <= 34:
        return False
    moved = raw[4:] + raw[:4]
    return int("".join(str(int(c, 36)) for c in moved)) % 97 == 1


_NOT_PHONE = (
    re.compile(r"^\d{4}[-./]\d{1,2}[-./]\d{1,2}$"),  # 2026-12-09
    re.compile(r"^\d{1,2}[-./]\d{1,2}[-./]\d{4}$"),  # 09/12/2026
    re.compile(r"^\d{1,3}(\.\d{1,3}){3,}$"),  # 1.32.0.5, IPs
)


def _phone(s: str) -> bool:
    n = len(_digits(s))
    if not 7 <= n <= 15:
        return False
    return not any(p.match(s.strip()) for p in _NOT_PHONE)


def _ipv4(s: str) -> bool:
    return all(int(part) <= 255 for part in s.split("."))


def _ipv6(s: str) -> bool:
    if not any(c.isalnum() for c in s):  # "::" on its own is usually code
        return False
    try:
        ipaddress.IPv6Address(s)
    except ValueError:
        return False
    return True


def _aws_secret(s: str) -> bool:
    """40 base64 characters that look random, not a commit id or a folder path."""
    mixed = all(any(test(c) for c in s) for test in (str.isupper, str.islower, str.isdigit))
    return mixed and s.count("/") <= 4


# "Order 20261228001", "Build #1234567": the number after these words is not a phone number.
_REFERENCE_WORD = re.compile(
    r"(?:\b(?:order|build|invoice|ticket|reference|ref|version|case|run|job|id)"
    r"(?:\s*(?:number|no\.?|id))?|#)\s*[:=#]?\s*$",
    re.IGNORECASE,
)

# The group "value" is what gets redacted, so the label stays readable.
_PASSWORD = re.compile(
    r"""(?:password|passwd|pwd)["']?\s*[:=]\s*["']?"""
    r"""(?P<value>(?<=")[^"]+(?=")|(?<=')[^']+(?=')|[^\s"']\S*)""",
    re.IGNORECASE,
)
_BEARER = re.compile(r"\bbearer\s+(?P<value>[\w.~+/=-]{16,})", re.IGNORECASE)


# Key shapes: one line each. (name, pattern)
API_KEY_SHAPES: tuple[tuple[str, str], ...] = (
    ("aws", r"AKIA[0-9A-Z]{16}"),
    ("github", r"gh[pousr]_[A-Za-z0-9]{36,}"),
    ("openai", r"sk-[A-Za-z0-9_-]{32,}"),
    ("slack", r"xox[abprs]-[A-Za-z0-9-]{10,}"),
    ("stripe", r"[sr]k_(?:live|test)_[A-Za-z0-9]{16,}"),
)

_API_KEY = "|".join(f"(?:{p})" for _, p in API_KEY_SHAPES)

# Order matters: where two overlap, the earlier detector wins, so whole secrets come first.
DETECTORS: tuple[Detector, ...] = (
    Detector("password", "Password", _PASSWORD),
    Detector("bearer", "Bearer token", _BEARER),
    Detector(
        "aws_secret",
        "AWS secret key",
        re.compile(r"(?<![A-Za-z0-9/+])[A-Za-z0-9/+]{40}(?![A-Za-z0-9/+=])"),
        _aws_secret,
    ),
    Detector("email", "Email address", re.compile(r"[\w.+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+")),
    Detector(
        "ipv6",
        "IP address",
        re.compile(
            r"(?<![\w.])(?<![0-9A-Fa-f]:)(?:[0-9A-Fa-f]{0,4}:){2,7}"
            r"(?:(?:\d{1,3}\.){3}\d{1,3}|[0-9A-Fa-f]{0,4})(?![\w:]|\.\d)"
        ),
        _ipv6,
    ),
    Detector("card", "Card number", re.compile(r"(?<![\w-])\d(?:[ -]?\d){12,18}(?![\w-])"), _luhn),
    Detector(
        "iban",
        "IBAN",
        re.compile(r"\b[A-Z]{2}\d{2}(?: ?[A-Z0-9]){11,30}\b"),
        _iban,
    ),
    Detector(
        "ssn",
        "US Social Security number",
        re.compile(r"(?<![\w.-])\d{3}-\d{2}-\d{4}(?![\w-])"),
    ),
    Detector(
        "phone",
        "Phone number",
        re.compile(r"(?<![\w.-])\+?(?:\(\d+\)|\d)[\d ()\-.]{5,}\d(?![\w-])"),
        _phone,
        _REFERENCE_WORD,
    ),
    Detector(
        "ipv4",
        "IP address",
        re.compile(r"(?<![\w.])\d{1,3}(?:\.\d{1,3}){3}(?![\w.])"),
        _ipv4,
    ),
    Detector("jwt", "Login token (JWT)", re.compile(r"\beyJ[\w-]+\.[\w-]+\.[\w-]+")),
    Detector("api_key", "API key", re.compile(rf"(?<![\w-])(?:{_API_KEY})(?![\w-])")),
)


def _find_in_box(box: TextBox, detectors: Iterable[Detector]) -> list[Finding]:
    taken: list[tuple[int, int]] = []
    found: list[Finding] = []
    for det in detectors:
        for m in det.pattern.finditer(box.text):
            group = "value" if "value" in det.pattern.groupindex else 0
            s, e = m.span(group)
            text = m.group(group)
            if any(s < te and ts < e for ts, te in taken):
                continue
            if det.check and not det.check(text):
                continue
            if det.not_after and text.isdigit() and det.not_after.search(box.text[:s]):
                continue
            taken.append((s, e))
            x, y, w, h = box.sub_box(s, e)
            found.append(Finding(det.id, det.label, text, x, y, w, h))
    return found


def find_sensitive(boxes: Iterable[TextBox], kinds: Iterable[str] | None = None) -> list[Finding]:
    """Findings in `boxes`, top to bottom then left to right. `kinds` limits the detectors."""
    known = {d.id for d in DETECTORS}
    wanted = None if kinds is None else set(kinds)
    if wanted is not None and not wanted <= known:
        raise ValueError(f"unknown kind(s): {sorted(wanted - known)}")
    chosen = [d for d in DETECTORS if wanted is None or d.id in wanted]
    out: list[Finding] = []
    for box in boxes:
        out.extend(_find_in_box(box, chosen))
    return sorted(out, key=lambda f: (f.y, f.x))

import hashlib
import io
from pathlib import Path

import pytest

from snapdoc import ocr_models
from snapdoc.ocr_models import ModelChecksumError, ModelDownloadError, ModelFile

PAYLOADS = {"a.whl": b"alpha" * 1000, "b.whl": b"beta" * 700}


def fake_files(payloads=PAYLOADS):
    return tuple(
        ModelFile(
            name=name,
            url=f"https://files.example.test/{name}",
            sha256=hashlib.sha256(data).hexdigest(),
            size=len(data),
        )
        for name, data in payloads.items()
    )


class FakeOpener:
    """Serves bytes by URL and records every URL it was asked for."""

    def __init__(self, payloads=PAYLOADS):
        self.by_url = {f"https://files.example.test/{n}": d for n, d in payloads.items()}
        self.seen: list[str] = []

    def __call__(self, url):
        self.seen.append(url)
        return io.BytesIO(self.by_url[url])


@pytest.fixture
def pack(tmp_path, monkeypatch):
    monkeypatch.setenv("SNAPDOC_OCR_DIR", str(tmp_path / "ocr"))
    monkeypatch.setattr(ocr_models, "MODEL_FILES", fake_files())
    return tmp_path / "ocr"


def test_download_and_installed(pack):
    assert not ocr_models.is_installed()
    seen = []
    ocr_models.download(progress=lambda d, t: seen.append((d, t)), opener=FakeOpener())
    assert ocr_models.is_installed()
    assert (pack / "a.whl").read_bytes() == PAYLOADS["a.whl"]
    assert ocr_models.total_bytes() == sum(len(v) for v in PAYLOADS.values())
    assert seen[-1] == (ocr_models.total_bytes(), ocr_models.total_bytes())
    assert [d for d, _ in seen] == sorted(d for d, _ in seen)


def test_bad_checksum_leaves_nothing(pack):
    bad = {**PAYLOADS, "b.whl": b"BETA" * 700}  # same size, different bytes
    with pytest.raises(ModelChecksumError):
        ocr_models.download(opener=FakeOpener(bad))
    assert not [p for p in pack.iterdir() if p.name == "b.whl" or p.suffix == ".part"]
    assert not ocr_models.is_installed()


def test_network_error_message(pack):
    def broken(url):
        raise OSError("no route")

    with pytest.raises(ModelDownloadError) as err:
        ocr_models.download(opener=broken)
    assert "files.example.test" in str(err.value)
    assert str(pack) in str(err.value)
    assert not list(pack.glob("*.part"))


def test_no_download_when_installed(pack):
    ocr_models.download(opener=FakeOpener())
    second = FakeOpener()
    ocr_models.download(opener=second)
    assert second.seen == []


def test_only_listed_urls(pack):
    opener = FakeOpener()
    ocr_models.download(opener=opener)
    assert set(opener.seen) == {f.url for f in ocr_models.MODEL_FILES}


def test_env_overrides_dir(tmp_path, monkeypatch):
    monkeypatch.setenv("SNAPDOC_OCR_DIR", str(tmp_path / "x"))
    assert ocr_models.model_dir() == tmp_path / "x"
    monkeypatch.delenv("SNAPDOC_OCR_DIR")
    assert ocr_models.model_dir().parts[-2] == "ocr" or "SnapDoc" in str(ocr_models.model_dir())


def test_wrong_size_is_not_installed(pack):
    ocr_models.download(opener=FakeOpener())
    (pack / "a.whl").write_bytes(b"short")
    assert not ocr_models.is_installed()


def test_real_pins_match_adr():
    files = ModelFile  # the real table, not the fake one
    real = ocr_models.__dict__["MODEL_FILES"]
    assert len(real) == 12 and files
    assert all(f.url.startswith("https://files.pythonhosted.org/") for f in real)
    assert all(len(f.sha256) == 64 and f.size > 0 for f in real)
    assert sum(f.size for f in real) // 1_000_000 in range(90, 100)
    assert isinstance(Path(ocr_models.model_dir()), Path)

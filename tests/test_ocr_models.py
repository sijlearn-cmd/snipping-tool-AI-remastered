import hashlib
import io
import shutil
import zipfile
from pathlib import Path

import pytest

from snapdoc import ocr_models
from snapdoc.ocr_models import ModelChecksumError, ModelDownloadError, ModelFile


def make_wheel(members: dict[str, bytes]) -> bytes:
    """A wheel is a zip file (PEP 427); build a tiny one in memory."""
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        for name, data in members.items():
            zf.writestr(name, data)
    return buf.getvalue()


PAYLOADS = {
    "a.whl": make_wheel({"pkg_a/__init__.py": b"A = 1\n" * 50}),
    "b.whl": make_wheel({"pkg_b/__init__.py": b"B = 2\n" * 50, "pkg_b/data.txt": b"x" * 500}),
}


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
    assert (pack / "site" / "pkg_a" / "__init__.py").is_file()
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


def test_installed_means_marker(pack):
    ocr_models.download(opener=FakeOpener())
    marker = pack / "site" / ".snapdoc-pack"
    assert marker.read_text().strip() == ocr_models.PACK_VERSION
    marker.write_text("0")  # an older pack version is not installed
    assert not ocr_models.is_installed()
    marker.unlink()
    assert not ocr_models.is_installed()


def test_download_unpacks_wheels(pack):
    ocr_models.download(opener=FakeOpener())
    assert (pack / "site" / "pkg_b" / "data.txt").read_bytes() == b"x" * 500
    assert ocr_models.is_installed()
    assert not (pack / "site.part").exists()


def test_unpack_only_when_wheels_present(pack):
    pack.mkdir()
    for name, data in PAYLOADS.items():  # what a 0.3.0 tester has: wheels, no site/
        (pack / name).write_bytes(data)
    assert not ocr_models.is_installed()

    def fail(url):
        raise AssertionError(f"opened {url}")

    ocr_models.download(opener=fail)
    assert ocr_models.is_installed()
    assert (pack / "site" / "pkg_a" / "__init__.py").is_file()


@pytest.mark.parametrize("bad", ["../evil.py", "/abs/evil.py", "pkg/../../evil.py", "C:/evil.py"])
def test_zip_slip_refused(pack, monkeypatch, bad):
    payloads = {**PAYLOADS, "b.whl": make_wheel({"ok.py": b"1", bad: b"evil"})}
    monkeypatch.setattr(ocr_models, "MODEL_FILES", fake_files(payloads))
    with pytest.raises(ModelDownloadError):
        ocr_models.download(opener=FakeOpener(payloads))
    assert not ocr_models.is_installed()
    assert not (pack / "site").exists() and not (pack / "site.part").exists()
    assert not (pack.parent / "evil.py").exists() and not (pack / "evil.py").exists()


def test_half_unpack_is_not_installed(pack, monkeypatch):
    real_copy, calls = shutil.copyfileobj, []

    def full_disk(src, dst, *args):
        calls.append(1)
        if len(calls) == 2:
            raise OSError(28, "No space left on device")
        real_copy(src, dst, *args)

    monkeypatch.setattr(ocr_models.shutil, "copyfileobj", full_disk)
    with pytest.raises(ModelDownloadError):
        ocr_models.download(opener=FakeOpener())
    assert not (pack / "site").exists() and not (pack / "site.part").exists()
    assert not ocr_models.is_installed()
    monkeypatch.setattr(ocr_models.shutil, "copyfileobj", real_copy)

    def fail(url):
        raise AssertionError("the wheels were kept, so no network is needed")

    ocr_models.download(opener=fail)  # the next run starts the unpack again
    assert ocr_models.is_installed()


def test_real_pins_match_adr():
    files = ModelFile  # the real table, not the fake one
    real = ocr_models.__dict__["MODEL_FILES"]
    assert len(real) == 12 and files
    assert all(f.url.startswith("https://files.pythonhosted.org/") for f in real)
    assert all(len(f.sha256) == 64 and f.size > 0 for f in real)
    assert sum(f.size for f in real) // 1_000_000 in range(90, 100)
    assert isinstance(Path(ocr_models.model_dir()), Path)

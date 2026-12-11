"""Download the text-recognition files once, checking each against its SHA-256 (no Qt).

Design: docs/adr/0004-local-ocr.md. The only network use is the one-time download of the files
listed in `MODEL_FILES`, to the host named there. Nothing else is ever contacted.
"""

from __future__ import annotations

import hashlib
import os
import shutil
import sys
import zipfile
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path, PurePosixPath, PureWindowsPath
from typing import BinaryIO
from urllib.parse import urlparse
from urllib.request import urlopen

PACK_VERSION, CHUNK = "1", 1024 * 256
MARKER = ".snapdoc-pack"  # written last into site/: its version says the unpack is complete
Progress = Callable[[int, int], None]
Opener = Callable[[str], BinaryIO]


@dataclass(frozen=True)
class ModelFile:
    name: str
    url: str
    sha256: str
    size: int  # bytes


class ModelDownloadError(Exception):
    """The files could not be downloaded; the message says what to do by hand."""


class ModelChecksumError(ModelDownloadError):
    """A downloaded file is not the one we pinned (wrong size or SHA-256)."""


# Copied from the table in ADR 0004 (sizes read from PyPI). A Python bump is a new pack version.
MODEL_FILES: tuple[ModelFile, ...] = (
    ModelFile(
        "rapidocr_onnxruntime-1.4.4-py3-none-any.whl",
        "https://files.pythonhosted.org/packages/ba/12/1e5497183bdbe782dbb91bad1d0d2297dba4d2831b2652657f7517bfc6df/rapidocr_onnxruntime-1.4.4-py3-none-any.whl",
        "971d7d5f223a7a808662229df1ef69893809d8457d834e6373d3854bc1782cbf",
        14915192,
    ),
    ModelFile(
        "onnxruntime-1.32.0-cp312-cp312-win_amd64.whl",
        "https://files.pythonhosted.org/packages/a9/3e/27039badc39a1b01628b6b40b1ff1bf4a886e6dfb2f311c483606b7c86f7/onnxruntime-1.32.0-cp312-cp312-win_amd64.whl",
        "efe7456952c243a05a53d5b8732953625144642c2f3989094277f6217f0c0c40",
        16698767,
    ),
    ModelFile(
        "opencv_python_headless-5.1.0.95-cp37-abi3-win_amd64.whl",
        "https://files.pythonhosted.org/packages/26/d1/a52c8d8e1cecf86725930170dfba1c7c1f59674ac8f131e96583aa41433d/opencv_python_headless-5.1.0.95-cp37-abi3-win_amd64.whl",
        "2fd11ce2e88feb28869ad5762a31546ce0062e7c55c130c425ccd3918a19e4fa",
        47789463,
    ),
    ModelFile(
        "numpy-2.5.5-cp312-cp312-win_amd64.whl",
        "https://files.pythonhosted.org/packages/d1/71/b1ce51834c21020d189332979d38ba7350eb6cd7ca8c8ec424a663b0ca6f/numpy-2.5.5-cp312-cp312-win_amd64.whl",
        "919eb420662b0b4ba34889df503f3d5329775b0c1d5f7e5f5af4fba8315b1e30",
        12580189,
    ),
    ModelFile(
        "shapely-2.2.0-cp312-cp312-win_amd64.whl",
        "https://files.pythonhosted.org/packages/f6/26/ba9192f0a72c830aa8cc1c61e207ada57cc54b7de81668b1836f575ee717/shapely-2.2.0-cp312-cp312-win_amd64.whl",
        "90895df6542ae039fc6557dec6194e3509e883fbd6f5788e3c3e7a38fe46b257",
        1791280,
    ),
    ModelFile(
        "pyclipper-1.4.0-cp312-cp312-win_amd64.whl",
        "https://files.pythonhosted.org/packages/97/77/dfea08e3b230b82ee22543c30c35d33d42f846a77f96caf7c504dd54fab1/pyclipper-1.4.0-cp312-cp312-win_amd64.whl",
        "d1e5498d883b706a4ce636247f0d830c6eb34a25b843a1b78e2c969754ca9037",
        104619,
    ),
    ModelFile(
        "protobuf-7.36.2-cp310-abi3-win_amd64.whl",
        "https://files.pythonhosted.org/packages/8a/55/b77bda4e5e5f5971fb51b07663694690e9afdb9402136c16a522bd621cad/protobuf-7.36.2-cp310-abi3-win_amd64.whl",
        "a300819d441e078a5608c0d3c709796bb548136058fda017ae51d425b44fd353",
        456514,
    ),
    ModelFile(
        "pyyaml-6.0.4-cp312-cp312-win_amd64.whl",
        "https://files.pythonhosted.org/packages/a3/95/307a6ceafbad9a08300743d19329c31726224e583e05c4fe5358522ba283/pyyaml-6.0.4-cp312-cp312-win_amd64.whl",
        "131d11bd9b60d705a6388366d77ed67850995a4d2be85fe149785a257c17e531",
        154452,
    ),
    ModelFile(
        "packaging-26.4-py3-none-any.whl",
        "https://files.pythonhosted.org/packages/ba/7b/5504f91c9c2733f693d7759e50ede5d27119d4da7e5836c46d3b5ff81d56/packaging-26.4-py3-none-any.whl",
        "81383611a09c1bc0b08b76e0fd5829d7c6824c65b27a6aee339da133f4233ea2",
        140049,
    ),
    ModelFile(
        "tqdm-4.70.1-py3-none-any.whl",
        "https://files.pythonhosted.org/packages/a7/03/921a3d3c75785aca9ebfbfcabfbc3a1be12e2ab5265deb026d55a5a3f83e/tqdm-4.70.1-py3-none-any.whl",
        "c293e525e6fef9c20e8728fd4612df02a0aa31bb5fe91ecd93e123b1b7bffa73",
        80199,
    ),
    ModelFile(
        "flatbuffers-25.12.19-py2.py3-none-any.whl",
        "https://files.pythonhosted.org/packages/e8/2d/d2a548598be01649e2d46231d151a6c56d10b964d94043a335ae56ea2d92/flatbuffers-25.12.19-py2.py3-none-any.whl",
        "7634f50c427838bb021c2d66a3d1168e9d199b0607e6329399f04846d42e20b4",
        26661,
    ),
    ModelFile(
        "six-1.17.0-py2.py3-none-any.whl",
        "https://files.pythonhosted.org/packages/b7/ce/149a00dd41f10bc29e5921b496af8b574d8413afcd5e30dfa0ed46c2cc5e/six-1.17.0-py2.py3-none-any.whl",
        "4721f391ed90541fddacab5acf947aa0d3dc7d27b2e1e8eda2be8970586c3274",
        11050,
    ),
)


def model_dir() -> Path:
    """Per-user folder for the files. `SNAPDOC_OCR_DIR` overrides it (for tests)."""
    override = os.environ.get("SNAPDOC_OCR_DIR")
    if override:
        return Path(override)
    if sys.platform == "win32":
        base = Path(os.environ.get("LOCALAPPDATA") or Path.home() / "AppData" / "Local")
    else:
        base = Path(os.environ.get("XDG_DATA_HOME") or Path.home() / ".local" / "share")
    return base / "SnapDoc" / "ocr" / PACK_VERSION


def total_bytes() -> int:
    return sum(f.size for f in MODEL_FILES)


def _present(folder: Path, f: ModelFile) -> bool:
    path = folder / f.name
    return path.is_file() and path.stat().st_size == f.size


def site_dir() -> Path:
    """Where the wheels are unpacked; this is the folder added to `sys.path`."""
    return model_dir() / "site"


def is_installed() -> bool:
    """The wheels are unpacked: the marker exists and has this pack's version."""
    try:
        return (site_dir() / MARKER).read_text(encoding="utf-8").strip() == PACK_VERSION
    except OSError:
        return False


def _fetch(f: ModelFile, folder: Path, opener: Opener, report: Callable[[int], None]) -> None:
    """Write one file under a temporary name and rename it only after the checks pass."""
    tmp = folder / (f.name + ".part")
    digest = hashlib.sha256()
    size = 0
    try:
        src = opener(f.url)
        try:
            with tmp.open("wb") as out:
                while chunk := src.read(CHUNK):
                    out.write(chunk)
                    digest.update(chunk)
                    size += len(chunk)
                    report(len(chunk))
        finally:
            src.close()
        if size != f.size or digest.hexdigest() != f.sha256:
            raise ModelChecksumError(
                f"{f.name} did not match its expected checksum, so it was deleted. "
                "Try again, or copy the files by hand into " + str(folder)
            )
        tmp.replace(folder / f.name)
    finally:
        tmp.unlink(missing_ok=True)


def _safe_member(name: str) -> bool:
    """False for an absolute path, a drive letter or any `..` part (zip-slip, OWASP)."""
    if not name or name.startswith(("/", "\\")):
        return False
    return not (PureWindowsPath(name).anchor or ".." in PurePosixPath(name.replace("\\", "/")).parts)


def _unpack_wheel(wheel: Path, dest: Path) -> None:
    """Extract one wheel (a zip, PEP 427) into `dest`, refusing unsafe member paths."""
    with zipfile.ZipFile(wheel) as zf:
        members = zf.infolist()
        for m in members:
            if not _safe_member(m.filename):
                raise ModelDownloadError(f"{wheel.name} holds an unsafe path ({m.filename!r}); not unpacked.")
        for m in members:
            target = dest / m.filename
            if m.is_dir():
                target.mkdir(parents=True, exist_ok=True)
                continue
            target.parent.mkdir(parents=True, exist_ok=True)
            with zf.open(m) as src, target.open("wb") as out:
                shutil.copyfileobj(src, out)


def unpack() -> None:
    """Unpack every wheel into `site/`: build `site.part/`, then rename, so a half job is never used."""
    folder = model_dir()
    part, site = folder / "site.part", site_dir()
    shutil.rmtree(part, ignore_errors=True)
    try:
        part.mkdir(parents=True)
        for f in MODEL_FILES:
            _unpack_wheel(folder / f.name, part)
        (part / MARKER).write_text(PACK_VERSION, encoding="utf-8")  # last: marks it complete
        shutil.rmtree(site, ignore_errors=True)
        part.replace(site)
    except (OSError, zipfile.BadZipFile) as err:
        shutil.rmtree(part, ignore_errors=True)
        raise ModelDownloadError(
            f"The text recognition files could not be unpacked into {folder} ({err}). "
            "Free some disk space and try again."
        ) from err
    except BaseException:
        shutil.rmtree(part, ignore_errors=True)
        raise
    for f in MODEL_FILES:  # the wheels are no longer needed (saves about 95 MB)
        (folder / f.name).unlink(missing_ok=True)


def download(progress: Progress | None = None, opener: Opener | None = None) -> None:
    """Download any missing wheels into `model_dir()`, then unpack them to `site/`.

    Opens nothing if the pack is unpacked, and only unpacks if the wheels are already there.
    """
    if is_installed():
        return
    folder = model_dir()
    open_url: Opener = opener or (lambda url: urlopen(url, timeout=30))  # noqa: S310 (https only)
    total = total_bytes()
    done = 0

    def report(n: int) -> None:
        nonlocal done
        done += n
        if progress:
            progress(done, total)

    try:
        folder.mkdir(parents=True, exist_ok=True)
        for f in MODEL_FILES:
            if _present(folder, f):
                report(f.size)
                continue
            _fetch(f, folder, open_url, report)
        unpack()
    except ModelDownloadError:
        raise
    except OSError as err:
        raise ModelDownloadError(
            f"Text recognition needs a one-time download (about {total // 1_000_000} MB) from "
            f"{', '.join(sorted({urlparse(f.url).hostname or '?' for f in MODEL_FILES}))}, which could not be reached ({err}). Ask IT to allow it, or copy the "
            f"files into this folder: {folder}"
        ) from err

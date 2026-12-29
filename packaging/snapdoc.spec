# PyInstaller recipe for a standalone SnapDoc app (no Python needed on the target PC).
# Build from the repo root:   pyinstaller packaging/snapdoc.spec
# Result: dist/SnapDoc/SnapDoc.exe (Windows). packaging/installer.iss turns that folder into
# SnapDoc-Setup.exe; or zip the whole dist/SnapDoc folder for a "portable" copy.
# -*- mode: python ; coding: utf-8 -*-
import os
import sys

from PyInstaller.utils.hooks import collect_data_files, collect_submodules

from snapdoc.icon import write_ico

# The .ico is generated from code (snapdoc/icon.py), so there is no binary file to keep in sync.
icon_path = str(write_ico(os.path.join(workpath, "SnapDoc.ico")))  # noqa: F821 (PyInstaller global)

# pynput picks its backend (Windows/macOS/Linux) at runtime, so PyInstaller can't see it.
hidden = collect_submodules("pynput")

# Smart captions (card 111): comtypes writes its UI Automation wrapper (comtypes.gen.*) the first
# time it runs, which a frozen app may not be able to do. The build workflow generates it before
# PyInstaller; collecting the submodules bundles it. `--self-test` checks the wrapper loads.
hidden += collect_submodules("comtypes")
if sys.platform == "win32":
    # The wrapper is generated code that nothing imports by name, so make sure it is seen even if the
    # scan above ran before it existed: generate/load it now and list every comtypes.gen module.
    import comtypes.client

    comtypes.client.GetModule("UIAutomationCore.dll")
    from comtypes.gen import UIAutomationClient  # noqa: F401

    hidden += sorted(m for m in sys.modules if m.startswith("comtypes.gen."))

# Libraries that read their own template/font files at runtime. Without these, Word export
# crashed in the packaged app ("default-header.xml not found"); `--self-test` catches this.
datas = collect_data_files("docx") + collect_data_files("reportlab")
# PDF text in any language (ADR 0007): the bundled fonts, and the library that joins Nepali letters.
# ReportLab imports uharfbuzz in a try block and silently does without it, so name it here.
datas += collect_data_files("snapdoc", includes=["fonts/*"])
hidden += collect_submodules("uharfbuzz")
# python-docx finds templates via "docx/parts/../templates", so the docx/parts folder must exist
# on disk too: also copy python-docx's .py files next to the bundle ("pyz+py").
collection_mode = {"docx": "pyz+py"}

# Big Qt parts SnapDoc never uses; leaving them out makes the download much smaller.
excludes = [
    "PySide6.QtWebEngineCore", "PySide6.QtWebEngineWidgets", "PySide6.QtWebEngineQuick",
    "PySide6.Qt3DCore", "PySide6.QtQuick", "PySide6.QtQml", "PySide6.QtPdf", "PySide6.QtMultimedia",
    "tkinter", "pytest",
    # OCR engine: ships as a ~95 MB download pack, not in the installer (ADR 0004).
    "rapidocr_onnxruntime", "onnxruntime", "cv2",
]

a = Analysis(  # noqa: F821
    ["snapdoc_entry.py"],
    pathex=["../src"],
    datas=datas,
    hiddenimports=hidden,
    module_collection_mode=collection_mode,
    excludes=excludes,
    noarchive=False,
)
pyz = PYZ(a.pure)  # noqa: F821
exe = EXE(  # noqa: F821
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,   # "one-folder" build: starts faster than a single-file exe
    name="SnapDoc",
    icon=icon_path,
    console=False,           # no black console window behind the app
    upx=False,
)
coll = COLLECT(exe, a.binaries, a.datas, name="SnapDoc", upx=False)  # noqa: F821

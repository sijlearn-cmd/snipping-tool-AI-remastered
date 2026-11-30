# PyInstaller recipe for a standalone SnapDoc app (no Python needed on the target PC).
# Build from the repo root:   pyinstaller packaging/snapdoc.spec
# Result: dist/SnapDoc/SnapDoc.exe (Windows) - zip the whole dist/SnapDoc folder to share it.
# -*- mode: python ; coding: utf-8 -*-
from PyInstaller.utils.hooks import collect_submodules

# pynput picks its backend (Windows/macOS/Linux) at runtime, so PyInstaller can't see it.
hidden = collect_submodules("pynput")

# Big Qt parts SnapDoc never uses; leaving them out makes the download much smaller.
excludes = [
    "PySide6.QtWebEngineCore", "PySide6.QtWebEngineWidgets", "PySide6.QtWebEngineQuick",
    "PySide6.Qt3DCore", "PySide6.QtQuick", "PySide6.QtQml", "PySide6.QtPdf", "PySide6.QtMultimedia",
    "tkinter", "pytest",
]

a = Analysis(
    ["snapdoc_entry.py"],
    pathex=["../src"],
    hiddenimports=hidden,
    excludes=excludes,
    noarchive=False,
)
pyz = PYZ(a.pure)
exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,   # "one-folder" build: starts faster than a single-file exe
    name="SnapDoc",
    console=False,           # no black console window behind the app
    upx=False,
)
coll = COLLECT(exe, a.binaries, a.datas, name="SnapDoc", upx=False)

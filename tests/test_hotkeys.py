from snapdoc import hotkeys
from snapdoc.hotkeys import Hotkey, parse


def test_defaults_are_fkeys():
    b = hotkeys.load({})
    assert {a: h.text for a, h in b.items()} == {
        "full": "F9",
        "region": "F10",
        "repeat_region": "Shift+F10",
        "window": "F11",
        "record": "F8",
    }
    assert list(b) == list(hotkeys.ACTIONS)


def test_presets_complete_and_unique():
    for name, preset in hotkeys.PRESETS.items():
        b = hotkeys.load(preset)
        assert set(b) == set(hotkeys.ACTIONS), name
        assert hotkeys.duplicates(b) == [], name
    assert hotkeys.PRESETS["printscreen"]["full"] == "Print"


def test_parse_normalises():
    a, b, c = parse("shift+f10"), parse("Shift+F10"), parse("F10+Shift")
    assert a == b == c
    assert isinstance(a, Hotkey) and a.text == "Shift+F10"
    assert parse("ctrl+shift+1").text == "Ctrl+Shift+1"  # type: ignore[union-attr]


def test_parse_rejects_junk():
    for bad in ("Ctrl+", "", "  ", "Shift+Ctrl", "F10+F11", "banana", "F99", "+"):
        assert parse(bad) is None, bad


def test_duplicates():
    b = hotkeys.load({"region": "F10", "window": "F10"})
    assert hotkeys.duplicates(b) == [("region", "window")]


def test_windows_warning():
    w = hotkeys.windows_warning(parse("Shift+F10"))  # type: ignore[arg-type]
    assert w and "context menu" in w
    assert hotkeys.windows_warning(parse("Ctrl+Shift+3")) is None  # type: ignore[arg-type]
    assert hotkeys.windows_warning(parse("F10"))  # type: ignore[arg-type]


def test_load_falls_back_per_action():
    b = hotkeys.load({"full": "Ctrl+Shift+1", "region": "nonsense+", "window": ""})
    assert b["full"].text == "Ctrl+Shift+1"
    assert b["region"].text == "F10"
    assert b["window"].text == "F11"
    assert b["record"].text == "F8"
    assert hotkeys.dump(b)["full"] == "Ctrl+Shift+1"


def test_to_pynput():
    assert hotkeys.to_pynput(parse("Shift+F10")) == "<shift>+<f10>"  # type: ignore[arg-type]
    assert hotkeys.to_pynput(parse("Ctrl+Shift+3")) == "<ctrl>+<shift>+3"  # type: ignore[arg-type]
    assert hotkeys.to_pynput(parse("Print")) == "<print_screen>"  # type: ignore[arg-type]

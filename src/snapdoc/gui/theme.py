"""Light / dark / system design tokens for the app window (GUI only — exports never change).

A theme is a dict of colour *tokens* (window, panel, text, ...); radius, spacing and type size are
token tables too. One Qt stylesheet (QSS, Qt's version of CSS) is filled in from them, so adding a
theme means adding one dict. Values and their Fluent 2 names are in docs/UI_SPEC.md section 6.
The choice is saved in QSettings and applied at start-up (gui/app.py).
"""

from __future__ import annotations

from string import Template

from PySide6.QtCore import QPointF, QSettings, Qt
from PySide6.QtGui import QColor, QFont, QGuiApplication, QPainter, QPen
from PySide6.QtWidgets import QApplication, QProxyStyle, QStyle, QStyleOptionToolButton, QToolButton, QWidget

THEMES = ("light", "dark", "navy_sky", "system")  # the order the toolbar button cycles through
SETTINGS_KEY = "theme"

# Each token's comment names its Fluent 2 alias (@fluentui/tokens), see docs/UI_SPEC.md section 6.1.
LIGHT = {
    "window": "#f5f5f5",  # neutralBackground3
    "panel": "#ffffff",  # neutralBackground1
    "canvas": "#ebebeb",  # neutralBackground5
    "hover": "#ebebeb",  # subtleBackgroundSelected
    "pressed": "#e0e0e0",  # subtleBackgroundPressed
    "text": "#242424",  # neutralForeground1
    "muted": "#616161",  # neutralForeground3
    "text_disabled": "#bdbdbd",  # neutralForegroundDisabled
    "border": "#d1d1d1",  # neutralStroke1
    "divider": "#e0e0e0",  # neutralStroke2
    "border_strong": "#616161",  # neutralStrokeAccessible
    "accent": "#0f6cbd",  # brandForeground1
    "accent_fill": "#0f6cbd",  # brandBackground
    "accent_fill_hover": "#115ea3",  # brandBackgroundHover
    "accent_fill_pressed": "#0c3b5e",  # brandBackgroundPressed
    "accent_subtle": "#ebf3fc",  # brandBackground2
    "on_accent": "#ffffff",  # neutralForegroundOnBrand
    "focus": "#000000",  # strokeFocus2
    "success": "#0e700e",  # green shade10
    "danger": "#bc2f32",  # red shade10
    "warning": "#c43501",  # darkOrange shade10
    "danger_subtle": "#fdf6f6",  # red tint60
}
# "Navy and sky" (card 96): a light theme in navy and blue. Only the brand tokens differ from LIGHT.
# The bright logo blue #0099D8 gives white text only 3.2 : 1, so accents use #0076BC (4.9 : 1).
NAVY_SKY = {
    **LIGHT,
    "window": "#F7F9FB",  # cool grey, so the blue reads as brand
    "border": "#B9C3CD",  # decorative
    "muted": "#5C5D60",  # 6.6 : 1 (the logo grey #77787B fails as text)
    "accent": "#0076BC",  # logo blue
    "accent_fill": "#0076BC",  # white text 4.9 : 1
    "accent_fill_hover": "#00629D",  # one step darker
    "accent_fill_pressed": "#003057",  # navy
    "accent_subtle": "#E6F4FB",  # checked-tool background
    "focus": "#003057",  # navy focus ring
}
DARK = {
    "window": "#1f1f1f",  # neutralBackground2
    "panel": "#292929",  # neutralBackground1
    "canvas": "#141414",  # neutralBackground3
    "hover": "#383838",  # subtleBackgroundHover
    "pressed": "#2e2e2e",  # subtleBackgroundPressed
    "text": "#ffffff",  # neutralForeground1
    "muted": "#adadad",  # neutralForeground3
    "text_disabled": "#5c5c5c",  # neutralForegroundDisabled
    "border": "#666666",  # neutralStroke1
    "divider": "#525252",  # neutralStroke2
    "border_strong": "#adadad",  # neutralStrokeAccessible
    "accent": "#479ef5",  # brandForeground1
    "accent_fill": "#115ea3",  # brandBackground
    "accent_fill_hover": "#0f6cbd",  # brandBackgroundHover
    "accent_fill_pressed": "#0c3b5e",  # brandBackgroundPressed
    "accent_subtle": "#082338",  # brandBackground2
    "on_accent": "#ffffff",  # neutralForegroundOnBrand
    "focus": "#ffffff",  # strokeFocus2
    "success": "#54b054",  # green tint30
    "danger": "#e37d80",  # red tint30
    "warning": "#e9835e",  # darkOrange tint30
    "danger_subtle": "#3f1011",  # red shade40
}

CHEVRON_ROOM = 14  # px added to a menu button for its chevron
RADIUS = {"control": 4, "overlay": 8}  # px: Windows 11 ControlCornerRadius / OverlayCornerRadius
SPACING = {"xs": 4, "s": 8, "m": 12, "l": 16, "xl": 24}  # px, 4 px grid
TYPE_SCALE = {  # role -> (pixel size, font weight)
    "caption": (12, 400),
    "body": (14, 400),
    "body_strong": (14, 600),
    "subtitle": (20, 600),
}
FONT_FAMILIES = ["Segoe UI Variable Text", "Segoe UI", "Helvetica Neue", "Arial", "sans-serif"]
ROLES = ("caption", "body_strong", "subtitle", "danger")  # values for a widget's `role` property

# $name placeholders (not {name}) because QSS itself uses { } for its blocks.
QSS = Template("""
QWidget { background: $window; color: $text; }
QWidget:disabled { color: $text_disabled; }
QToolTip { background: $panel; color: $text; border: 1px solid $border;
    border-radius: ${radius_control}px; }
QLineEdit, QTextEdit, QPlainTextEdit, QSpinBox, QComboBox, QListWidget, QListView,
QAbstractItemView, QScrollArea, QGraphicsView {
    background: $panel; color: $text; border: 1px solid $border; border-radius: ${radius_control}px;
}
QMenu, QGroupBox { background: $panel; color: $text; border: 1px solid $border;
    border-radius: ${radius_overlay}px; }
QGroupBox { margin-top: 1.2em; padding: ${space_m}px; }
QGroupBox::title { subcontrol-origin: margin; left: ${space_m}px; color: $muted; }
QGroupBox[card="true"] { background: $panel; border: 1px solid $divider; border-radius: ${radius_overlay}px; margin-top: 1.4em; padding: ${space_xs}px; padding-top: ${space_m}px; }
QGroupBox[card="true"]::title { subcontrol-origin: margin; left: ${space_s}px; color: $text; }
QAbstractItemView::item:selected, QMenu::item:selected { background: $accent_fill; color: $on_accent; }
QAbstractItemView::item:hover:!selected { background: $hover; }
QLineEdit:focus, QTextEdit:focus, QPlainTextEdit:focus, QSpinBox:focus, QComboBox:focus {
    border-bottom: 2px solid $accent;
}
QPushButton { background: $panel; color: $text; border: 1px solid $border;
    border-radius: ${radius_control}px; padding: 3px ${space_s}px; }
QToolButton, QPushButton:flat { background: transparent; color: $text; border: none;
    border-radius: ${radius_control}px; padding: 3px ${space_s}px; }
QPushButton:hover { background: $hover; }
QPushButton:pressed { background: $pressed; }
QToolButton:hover, QPushButton:flat:hover { background: $hover; }
QToolButton:pressed, QPushButton:flat:pressed { background: $pressed; }
QPushButton:checked { background: $accent_subtle; color: $accent; border-color: $accent; }
QToolButton:checked, QPushButton:flat:checked { background: $accent_subtle; color: $accent; border: none; }
QPushButton[status="pass"]:checked { background: $panel; color: $success; border: 1px solid $success; }
QPushButton[status="fail"]:checked { background: $panel; color: $danger; border: 1px solid $danger; }
QPushButton[status="blocked"]:checked { background: $panel; color: $warning; border: 1px solid $warning; }
QPushButton:disabled { background: $panel; color: $text_disabled; border-color: $divider; }
QToolButton:disabled, QPushButton:flat:disabled { background: transparent; color: $text_disabled; }
QPushButton:focus { border: 2px solid $focus; }
QToolButton:focus, QPushButton:flat:focus { border: 2px solid $focus; }
QToolButton::menu-indicator { image: none; width: 0; }
QToolButton::menu-button { border: none; width: ${space_m}px; }
QToolBar { background: $window; border: none; border-bottom: 1px solid $divider; spacing: ${space_xs}px; }
QStatusBar, QStatusBar QLabel { color: $muted; }
QSplitter::handle { background: $divider; }
QSplitter::handle:horizontal { width: 1px; border-left: 2px solid $window; border-right: 2px solid $window; }
QSplitter::handle:vertical { height: 1px; border-top: 2px solid $window; border-bottom: 2px solid $window; }
QFrame[divider="true"] { background: $divider; border: none; }
QCheckBox, QRadioButton, QLabel { background: transparent; }
QLabel[role="caption"] { font-size: 12px; font-weight: 400; color: $muted; }
QLabel[role="body_strong"] { font-size: 14px; font-weight: 600; }
QLabel[role="subtitle"] { font-size: 20px; font-weight: 600; }
QLabel[role="danger"] { color: $danger; }
""")

_current: dict[str, str] = LIGHT


class SnapStyle(QProxyStyle):
    """Fusion plus the two things a style sheet cannot draw: the check-box tick and the menu chevron.

    The project keeps no image files (ADR 0003) and QSS can only draw ::indicator ticks from an image,
    so these are painted with QPainter in the current theme's colours.
    """

    def __init__(self) -> None:
        super().__init__("Fusion")

    @staticmethod
    def _has_chevron(widget) -> bool:
        """A menu button with a text label gets a chevron beside it; icon-only buttons (the dots) get none."""
        return (
            isinstance(widget, QToolButton)
            and widget.menu() is not None
            and widget.popupMode() != QToolButton.ToolButtonPopupMode.MenuButtonPopup
            and widget.toolButtonStyle() != Qt.ToolButtonStyle.ToolButtonIconOnly
            and bool(widget.text())
        )

    def sizeFromContents(self, ctype, option, size, widget=None):  # noqa: N802 (Qt name)
        result = super().sizeFromContents(ctype, option, size, widget)
        if ctype == QStyle.ContentsType.CT_ToolButton and self._has_chevron(widget):
            result.setWidth(result.width() + CHEVRON_ROOM)
        return result

    def drawControl(self, element, option, painter, widget=None) -> None:  # noqa: N802 (Qt name)
        if element != QStyle.ControlElement.CE_ToolButtonLabel or not self._has_chevron(widget):
            super().drawControl(element, option, painter, widget)
            return
        option = QStyleOptionToolButton(option)
        option.rect = option.rect.adjusted(0, 0, -CHEVRON_ROOM, 0)
        super().drawControl(element, option, painter, widget)
        r = option.rect
        cx, cy = r.right() + CHEVRON_ROOM / 2 + 1, r.center().y() + 0.5
        pen = QPen(
            QColor(
                _current["text"]
                if option.state & QStyle.StateFlag.State_Enabled
                else _current["text_disabled"]
            ),
            1.4,
        )
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setPen(pen)
        painter.drawPolyline([QPointF(cx - 3, cy - 1.5), QPointF(cx, cy + 1.5), QPointF(cx + 3, cy - 1.5)])
        painter.restore()

    def drawPrimitive(self, element, option, painter, widget=None) -> None:  # noqa: N802 (Qt name)
        if element != QStyle.PrimitiveElement.PE_IndicatorCheckBox:
            super().drawPrimitive(element, option, painter, widget)
            return
        t = _current
        on = bool(option.state & QStyle.StateFlag.State_On)
        box = option.rect.adjusted(0, 0, -1, -1)
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        edge = QColor(t["accent_fill" if on else "border_strong"])
        painter.setPen(QPen(edge, 1))
        painter.setBrush(QColor(t["accent_fill"] if on else t["panel"]))
        r = RADIUS["control"] - 1
        painter.drawRoundedRect(box, r, r)
        if on:
            painter.setPen(
                QPen(
                    QColor(t["on_accent"]),
                    1.6,
                    Qt.PenStyle.SolidLine,
                    Qt.PenCapStyle.RoundCap,
                    Qt.PenJoinStyle.RoundJoin,
                )
            )
            painter.setBrush(Qt.BrushStyle.NoBrush)
            x, y, w, h = box.x(), box.y(), box.width(), box.height()
            painter.drawPolyline(
                [
                    QPointF(x + w * 0.24, y + h * 0.52),
                    QPointF(x + w * 0.43, y + h * 0.72),
                    QPointF(x + w * 0.78, y + h * 0.30),
                ]
            )
        painter.restore()


def _system_is_dark() -> bool:
    return QGuiApplication.styleHints().colorScheme() == Qt.ColorScheme.Dark


def tokens(name: str) -> dict[str, str]:
    """The colour tokens for a theme name. 'system' follows the OS; unknown names fall back to light."""
    if name == "system":
        return DARK if _system_is_dark() else LIGHT
    return {"dark": DARK, "navy_sky": NAVY_SKY}.get(name, LIGHT)


def stylesheet(name: str) -> str:
    values = {f"radius_{k}": str(v) for k, v in RADIUS.items()}
    values.update({f"space_{k}": str(v) for k, v in SPACING.items()})
    return QSS.substitute({**tokens(name), **values})


def current_tokens() -> dict[str, str]:
    """The colour tokens of the theme applied last (later cards read their colours from here)."""
    return _current


def set_role(widget: QWidget, role: str) -> None:
    """Give a widget a text role (caption, body_strong, ...) and re-apply the style sheet at once."""
    if role not in ROLES:
        raise ValueError(f"unknown role {role!r}; expected one of {ROLES}")
    widget.setProperty("role", role)
    style = widget.style()
    style.unpolish(widget)
    style.polish(widget)


def apply_theme(app: QApplication, name: str) -> None:
    global _current
    app.setStyle(SnapStyle())  # Fusion: the same base look on every OS, so the stylesheet looks the same too
    font = QFont()
    font.setFamilies(FONT_FAMILIES)
    font.setPixelSize(TYPE_SCALE["body"][0])
    app.setFont(font)
    _current = tokens(name)
    app.setStyleSheet(stylesheet(name))


def saved_theme(qs: QSettings) -> str:
    name = str(qs.value(SETTINGS_KEY, "system"))
    return name if name in THEMES else "light"


DISPLAY_NAMES = {"navy_sky": "Navy and sky"}


def display_name(name: str) -> str:
    """Menu text for a theme name: 'Dark', 'Navy and sky'."""
    return DISPLAY_NAMES.get(name, name.capitalize())


def label(name: str) -> str:
    """Text for the toolbar button, e.g. 'Theme: Dark'."""
    return f"Theme: {display_name(name)}"


def cycle_theme(qs: QSettings) -> str:
    """Toolbar handler: switch to the next theme, apply it now, remember it. Returns the button text."""
    name = THEMES[(THEMES.index(saved_theme(qs)) + 1) % len(THEMES)]
    qs.setValue(SETTINGS_KEY, name)
    app = QApplication.instance()
    if isinstance(app, QApplication):
        apply_theme(app, name)
    return label(name)

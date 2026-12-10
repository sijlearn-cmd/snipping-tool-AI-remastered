"""ReportForm: the report settings as flat cards (card 79). No dialogs are opened."""

from __future__ import annotations

import pytest
from PySide6.QtWidgets import QGroupBox

from snapdoc.export import templates
from snapdoc.gui import theme
from snapdoc.gui.report_form import ReportForm
from snapdoc.model import ReportSettings


@pytest.fixture
def form(qtbot):
    f = ReportForm(templates.available(None))
    qtbot.addWidget(f)
    f.set_settings(ReportSettings())
    return f


def test_round_trip_settings(form):
    s = ReportSettings(
        title="T",
        test_case_id="TC-1",
        tester="Ann",
        environment="Prod",
        description="d",
        header_text="H",
        footer_text="F",
        watermark_on=True,
        watermark_text="DRAFT",
        show_timestamps=False,
        page_numbers=False,
        include_env_info=False,
        cover_page=True,
        table_of_contents=True,
        steps_per_page=2,
        image_quality="high",
    )
    form.set_settings(s)
    assert form.settings() is s
    assert form.f_title.text() == "T" and form.f_case.text() == "TC-1"
    assert form.f_tester.text() == "Ann" and form.f_env.text() == "Prod"
    assert form.f_desc.toPlainText() == "d"
    assert form.f_header.text() == "H" and form.f_footer.text() == "F"
    assert form.f_wm_on.isChecked() and form.f_wm_text.text() == "DRAFT"
    assert not form.f_ts.isChecked() and not form.f_pn.isChecked() and not form.f_env_info.isChecked()
    assert form.f_cover.isChecked() and form.f_toc.isChecked()
    assert form.f_per_page.currentData() == 2 and form.f_quality.currentData() == "high"
    form.f_tester.setText("Bob")
    assert (s.tester, s.title, s.image_quality) == ("Bob", "T", "high")  # only the edited field moves


def test_sections_filter(qtbot):
    f = ReportForm(templates.available(None), sections={"report"})
    qtbot.addWidget(f)
    for w in (f.f_case, f.f_tester, f.f_env):
        assert w.isHidden()
    for w in (
        f.f_title,
        f.f_desc,
        f.f_template,
        f.f_per_page,
        f.f_header,
        f.f_footer,
        f.f_wm_on,
        f.f_wm_text,
    ):
        assert not w.isHidden()
    assert not f.f_quality.isHidden() and not f.f_logo_choose.isHidden()
    both = ReportForm(templates.available(None))
    qtbot.addWidget(both)
    assert not both.f_title.isHidden() and not both.f_env.isHidden()


def test_changed_fires_once(form):
    fired = []
    form.changed.connect(lambda: fired.append(1))
    form.f_footer.setText("Confidential")
    assert fired == [1] and form.settings().footer_text == "Confidential"
    form.f_cover.setChecked(True)
    assert fired == [1, 1] and form.settings().cover_page is True
    form.set_settings(ReportSettings(title="loaded"))  # loading is not an edit
    assert fired == [1, 1]


def test_card_style_uses_tokens(form):
    cards = form.findChildren(QGroupBox)
    assert len(cards) == 3
    for card in cards:
        assert card.property("card") is True or card.property("card") == "true"
        assert not card.findChildren(QGroupBox)  # one border per card: nothing framed inside it
    for name in ("light", "dark"):
        qss = theme.stylesheet(name)
        rule = next(line for line in qss.splitlines() if line.startswith('QGroupBox[card="true"] {'))
        tokens = theme.tokens(name)
        assert tokens["divider"] in rule and tokens["panel"] in rule
        assert "$" not in qss  # every placeholder was filled

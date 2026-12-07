"""The lead, summary and disclaimer are set with rules, not as filled boxes with a coloured edge."""

from pathlib import Path

CSS = (Path(__file__).resolve().parents[1] / "assets/clinical_theme.css").read_text(encoding="utf-8")


def first_rule(selector):
    start = CSS.index("\n" + selector + " {")
    return CSS[start:CSS.index("\n}", start)]


def test_no_boxed_card_with_a_coloured_left_edge():
    for selector in (".hc-header-problem", ".hc-what-i-built", ".hc-plain-summary-card", ".disclaimer-callout",
                     ".hc-plain-col", ".hc-bento-card"):
        rule = first_rule(selector)
        for banned in ("border-left", "border-radius", "box-shadow", "background"):
            assert banned not in rule, (selector, banned)


def test_the_built_items_are_numbered_and_ruled_apart():
    assert "counter-reset: wib" in first_rule(".hc-wib-grid")
    assert "border-top" in first_rule(".hc-wib-item")

import base64
from html.parser import HTMLParser
from pathlib import Path

from src.html_components import render_masthead_html


class MastheadParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.images = []

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if tag == "img" and "hc-brand-logo" in attributes.get("class", "").split():
            self.images.append(attributes)


def test_masthead_uses_the_full_vector_lockup_in_its_wide_slot():
    html = render_masthead_html()
    parser = MastheadParser()
    parser.feed(html)
    assert len(parser.images) == 1
    image = parser.images[0]
    assert image["src"].startswith("data:image/svg+xml;base64,")
    assert int(image["width"]) >= 180
    assert image["alt"] == "HiddenCare, Algorithmic Epidemiology Lab"
    svg = base64.b64decode(image["src"].split(",", 1)[1])
    root = Path(__file__).resolve().parents[1]
    assert svg == (root / "assets/brand/hiddencare-lockup.svg").read_bytes()
    assert b"<image" not in svg and b"<script" not in svg
    assert 'class="hc-brand">HIDDENCARE' not in html
    assert html.count("CDC NHANES Data") == 1


def test_lockup_can_shrink_with_the_masthead_without_distorting():
    css = (Path(__file__).resolve().parents[1] / "assets/clinical_theme.css").read_text(encoding="utf-8")
    start = css.index(".hc-brand-logo {")
    rule = css[start:css.index("}", start)]
    assert "width: 248px" in rule
    assert "max-width: 100%" in rule
    assert "height: auto" in rule


def test_the_separator_dot_is_dropped_where_the_tag_wraps_under_the_lockup():
    css = (Path(__file__).resolve().parents[1] / "assets/clinical_theme.css").read_text(encoding="utf-8")
    assert "@media (max-width: 420px) {" in css
    assert ".hc-header-meta .hc-meta-bullet { display: none; }" in css

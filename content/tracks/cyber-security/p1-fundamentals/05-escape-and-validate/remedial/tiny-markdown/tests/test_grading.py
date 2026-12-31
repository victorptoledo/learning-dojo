import random
from html.parser import HTMLParser

import pytest

from tiny import render


def test_escaping():
    assert render("""a & b < c > "d" 'e'""") == "<p>a &amp; b &lt; c &gt; &quot;d&quot; &#x27;e&#x27;</p>"
    assert render("&lt;") == "<p>&amp;lt;</p>"


def test_bold():
    assert render("a **b c** d **e**") == "<p>a <strong>b c</strong> d <strong>e</strong></p>"
    assert render("2 ** 3") == "<p>2 ** 3</p>"
    assert render("****") == "<p>****</p>"
    assert render("**a\n\nb**") == "<p>**a</p><p>b**</p>"


def test_code_has_no_format():
    assert render("`**x** <b>`") == "<p><code>**x** &lt;b&gt;</code></p>"
    assert render("`[a](https://b.example)`") == "<p><code>[a](https://b.example)</code></p>"
    assert render("one ` alone") == "<p>one ` alone</p>"


def test_links():
    rel = 'rel="nofollow noopener"'
    assert render("see [my page](https://a.example/x?b=1&c=2)!") == (
        f'<p>see <a href="https://a.example/x?b=1&amp;c=2" {rel}>my page</a>!</p>'
    )
    assert render("[**b**](HTTP://a.example)") == f'<p><a href="HTTP://a.example" {rel}><strong>b</strong></a></p>'
    assert render("[a](https://x.example/**b**)") == f'<p><a href="https://x.example/**b**" {rel}>a</a></p>'


@pytest.mark.parametrize(
    "text",
    [
        "[x](javascript:alert(1))",
        "[x](//evil.example)",
        "[x](data:text/html,hi)",
        "[x]( https://a.example)",
        "[x](https://)",
        "[x\ny](https://a.example)",
        "[x](ftp://a.example)",
    ],
)
def test_no_links(text):
    assert "<a" not in render(text)
    assert "[x" in render(text)


def test_paragraphs_and_lines():
    assert render("a\nb\n\n \n\nc\r\n\r\nd\n") == "<p>a<br>b</p><p>c</p><p>d</p>"
    assert render("") == render(" \n \n") == ""


class Reader(HTMLParser):
    def __init__(self):
        super().__init__()
        self.open = []

    def handle_starttag(self, tag, attrs):
        assert tag in {"p", "strong", "code", "a", "br"}, tag
        if tag == "a":
            assert [name for name, _ in attrs] == ["href", "rel"], attrs
            assert attrs[0][1].lower().startswith(("http://", "https://")), attrs
        else:
            assert attrs == [], attrs
        self.open.append(tag)


ATTACKS = [
    '[x](https://a.example"onmouseover="alert(1))',
    "[x](https://a.example'onclick='alert(1))",
    '<img src=x onerror="alert(1)">',
    "[<script>alert(1)</script>](https://a.example)",
    "`</code><script>`",
    "**<svg/onload=alert(1)>**",
    "[a](https://a.example/`b`)",
    "[a](https://b.example/[c](https://d.example\"x=\"))",
    "\0" + "0\0<script>",
    "[`x`](https://a.example)",
]


@pytest.mark.parametrize("attack", ATTACKS)
def test_attacks(attack):
    assert render("x") == "<p>x</p>"
    Reader().feed(render(attack))


def test_random_attacks():
    assert render("x") == "<p>x</p>"
    rng = random.Random(8)
    pieces = ["**", "`", "[", "](", ")", "https://a.example/", "javascript:", '"', "'", "<", ">", "\n", " ", "onclick=", "x", "&", "script", "\0", "1"]
    for _ in range(3_000):
        attack = "".join(rng.choices(pieces, k=14))
        Reader().feed(render(attack))

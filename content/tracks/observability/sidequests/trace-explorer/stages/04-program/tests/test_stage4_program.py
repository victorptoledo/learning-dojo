import json
import re
import subprocess
import sys
from html.parser import HTMLParser
from pathlib import Path

import pytest
import traces

PROGRAM = Path(traces.__file__)
BASE = 1_796_119_200_000_000_000


def raw(id, parent, start, end, name="work", **more):
    """A span as OTLP JSON writes it; times in milliseconds."""
    span = {
        "traceId": "ab" * 16,
        "spanId": id * 16,
        "name": name,
        "startTimeUnixNano": str(BASE + start * 1_000_000),
        "endTimeUnixNano": str(BASE + end * 1_000_000),
    }
    if parent:
        span["parentSpanId"] = parent * 16
    return {**span, **more}


def document(**services):
    resources = []
    for service, spans in services.items():
        about = [{"key": "service.name", "value": {"stringValue": service}}]
        resources.append({"resource": {"attributes": about}, "scopeSpans": [{"spans": spans}]})
    return {"resourceSpans": resources}


FIRST = document(
    shop=[raw("a", None, 0, 100, "pay", attributes=[{"key": "tries", "value": {"intValue": "2"}}])],
    bank=[raw("b", "a", 20, 75, "charge", status={"code": 2}), raw("c", "a", 30, 40, "check")],
)
OTHER = document(web=[{**raw("d", None, 0, 7, "<script>alert('x')</script> & co"), "traceId": "AC" * 16}])


def run(*arguments):
    command = [sys.executable, str(PROGRAM), *map(str, arguments)]
    return subprocess.run(command, capture_output=True, text=True, timeout=30)


@pytest.fixture
def file(tmp_path):
    path = tmp_path / "traces.jsonl"
    path.write_text(json.dumps(FIRST) + '\n{"resourceSpans": [\n\n' + json.dumps(OTHER) + "\n")
    return path


def test_stage4_list(file):
    result = run("list", file)
    lines = result.stdout.splitlines()
    assert result.returncode == 0
    assert result.stderr.strip() == "traces: skipped 1 broken lines"
    assert [line.split()[0] for line in lines] == ["ab" * 16, "ac" * 16]
    assert "100.0 ms" in lines[0]
    assert "3 spans" in lines[0]
    assert lines[0].endswith("shop: pay")


def test_stage4_list_with_conditions(file):
    for options in (
        ["--service", "bank", "--error"],
        ["--where", "tries=2"],
        ["--min-ms", "50", "--name", "charge"],
    ):
        assert [line[:2] for line in run("list", *options, file).stdout.splitlines()] == ["ab"]
    nothing = run("list", "--service", "web", "--error", file)
    assert (nothing.returncode, nothing.stdout) == (1, "")


def test_stage4_map_of_a_whole_document(tmp_path):
    path = tmp_path / "one.json"
    path.write_text(json.dumps(FIRST, indent=2))
    result = run("map", path)
    assert (result.returncode, result.stderr) == (0, "")
    assert result.stdout.strip() == "shop -> bank: 2 calls, 1 errors, p95 55.0 ms"


def test_stage4_waterfall(file):
    result = run("show", "AB", file)
    lines = result.stdout.splitlines()
    assert [line[:42] for line in lines] == [
        "|" + "#" * 8 + "-" * 22 + "#" * 10 + "|",
        "|" + " " * 8 + "#" * 22 + " " * 10 + "|",
        "|" + " " * 12 + "-" * 4 + " " * 24 + "|",
    ]
    rest = [re.fullmatch(r"\s*([\d.]+) ms (.*)", line[42:]).groups() for line in lines]
    assert [milliseconds for milliseconds, _ in rest] == ["100.0", "55.0", "10.0"]
    assert [names.split() for _, names in rest] == [
        ["shop:", "pay"],
        ["!", "bank:", "charge"],
        ["bank:", "check"],
    ]
    assert rest[0][1].index("shop") < rest[1][1].index("bank") == rest[2][1].index("bank")


class Page(HTMLParser):
    """Collects the text and the styles inside each element with data-span."""

    def __init__(self):
        super().__init__()
        self.spans = {}
        self.tags = []
        self.links = []
        self.current = None

    def handle_starttag(self, tag, attrs):
        self.tags.append(tag)
        attrs = dict(attrs)
        self.links += [attrs[name] for name in ("src", "href") if name in attrs]
        if "data-span" in attrs:
            self.current = self.spans.setdefault(attrs["data-span"], {"text": "", "styles": ""})
        if self.current is not None:
            self.current["styles"] += attrs.get("style", "") + ";"

    def handle_data(self, data):
        if self.current is not None:
            self.current["text"] += data


def page_of(path):
    page = Page()
    page.feed(path.read_text(encoding="utf-8"))
    return page


def test_stage4_page(file, tmp_path):
    target = tmp_path / "out.html"
    result = run("html", "ab", "-o", target, file)
    assert result.returncode == 0
    page = page_of(target)
    assert list(page.spans) == ["a" * 16, "b" * 16, "c" * 16]
    bank = page.spans["b" * 16]
    assert "bank: charge" in bank["text"]
    assert "55.0" in bank["text"]
    numbers = re.findall(r"(left|width):\s*([\d.]+)%", bank["styles"])
    assert ("left", 20.0) in [(name, float(value)) for name, value in numbers]
    assert ("width", 55.0) in [(name, float(value)) for name, value in numbers]


def test_stage4_page_is_safe_and_stands_alone(file, tmp_path):
    target = tmp_path / "out.html"
    run("html", "ac", "-o", target, file)
    page = page_of(target)
    assert "script" not in page.tags
    assert page.links == []
    assert "url(" not in target.read_text(encoding="utf-8")
    assert "<script>alert('x')</script> & co" in page.spans["d" * 16]["text"]


@pytest.mark.parametrize(
    "arguments",
    [["show", "a"], ["show", "ff"], ["html", "ff"], ["list", "--where", "tries"], ["explode"]],
)
def test_stage4_errors(file, arguments):
    result = run(*arguments, file)
    assert result.returncode == 2
    assert result.stderr.strip()
    assert "Traceback" not in result.stderr


def test_stage4_a_file_that_does_not_exist():
    result = run("list", "nothing-here.jsonl")
    assert result.returncode == 2
    assert "Traceback" not in result.stderr

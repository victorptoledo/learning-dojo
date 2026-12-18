"""Stage 1 contract: tools that open what the model needs, inside a token budget."""

from harness import call_tool, tool_definitions, workspace_tools

FILES = {
    "src/app.py": "\n".join(f"line {n} of app" for n in range(1, 61)),
    "src/db.py": "import sqlite3\n\ndef connect(path):\n    return sqlite3.connect(path)\n",
    "src/orders/service.py": "from src.db import connect\n\ndef place(order):\n    db = connect('shop.db')\n",
    "docs/README.md": "# Shop\nRun it with `python -m src.app`.\n",
}


def call(tools, name, **kw):
    return call_tool(tools, {"id": "t1", "name": name, "input": kw})


def test_three_tools_with_schemas():
    names = [d["name"] for d in tool_definitions(workspace_tools(FILES))]
    assert names == ["list_files", "read_lines", "search"]


def test_listing_files():
    tools = workspace_tools(FILES)
    assert call(tools, "list_files")["content"] == "docs/README.md\nsrc/app.py\nsrc/db.py\nsrc/orders/service.py"
    assert call(tools, "list_files", prefix="src/o")["content"] == "src/orders/service.py"
    assert call(tools, "list_files", prefix="lib/")["content"] == "no files under 'lib/'"
    small = workspace_tools(FILES, max_tokens=8)
    assert call(small, "list_files")["content"] == "docs/README.md\nsrc/app.py\n... 2 more (narrow the prefix)"


def test_search_answers_with_places():
    tools = workspace_tools(FILES)
    assert call(tools, "search", pattern=r"connect\(")["content"] == (
        "src/db.py:3: def connect(path):\n"
        "src/db.py:4: return sqlite3.connect(path)\n"
        "src/orders/service.py:4: db = connect('shop.db')"
    )
    assert call(tools, "search", pattern="connect", prefix="src/orders")["content"] == (
        "src/orders/service.py:1: from src.db import connect\nsrc/orders/service.py:4: db = connect('shop.db')"
    )
    assert call(tools, "search", pattern="nothing here")["content"] == "no matches"
    broken = call(tools, "search", pattern="(")
    assert broken["is_error"]
    assert broken["content"].startswith("error: bad pattern: ")


def test_long_results_are_cut_with_a_way_to_go_on():
    tools = workspace_tools(FILES, max_tokens=30)
    result = call(tools, "search", pattern="app")["content"].splitlines()
    assert result[0] == "docs/README.md:2: Run it with `python -m src.app`."
    assert result[-1] == "... 58 more matches (narrow the pattern or the prefix)"
    assert len(result) == 4


def test_reading_lines_in_windows():
    tools = workspace_tools(FILES)
    assert call(tools, "read_lines", path="src/db.py")["content"] == (
        "1| import sqlite3\n2| \n3| def connect(path):\n4|     return sqlite3.connect(path)"
    )
    assert call(tools, "read_lines", path="src/app.py", start=58, count=10)["content"] == (
        "58| line 58 of app\n59| line 59 of app\n60| line 60 of app"
    )
    window = call(workspace_tools(FILES, max_tokens=60), "read_lines", path="src/app.py", start=10)["content"]
    assert window.splitlines()[0] == "10| line 10 of app"
    assert window.splitlines()[-2:] == ["21| line 21 of app", "... continue with start=22"]
    assert len(call(tools, "read_lines", path="src/app.py", start=10)["content"].splitlines()) == 40


def test_mistakes_are_errors_the_model_can_fix():
    tools = workspace_tools(FILES)
    missing = call(tools, "read_lines", path="src/nope.py")
    assert missing["is_error"]
    assert missing["content"] == "error: no file 'src/nope.py'; use list_files"
    assert call(tools, "read_lines", path="src/db.py", start=9)["content"] == "error: src/db.py has 4 lines"
    assert call(tools, "read_lines", path="src/db.py", count=500)["content"] == "invalid input: $.count: must be at most 200"
    assert call(tools, "list_files", folder="src")["content"] == "invalid input: $.folder: not allowed"

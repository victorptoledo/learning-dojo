import json

from images import png

from mcp import McpServer
from media import dimensions, sniff


def test_a_png_is_recognised_and_measured():
    data = png(800, 600)
    assert sniff(data) == "image/png"
    assert dimensions(data) == (800, 600)


def test_tools_list_shows_a_registered_tool():
    server = McpServer("demo", "0.1.0")

    @server.tool("echo", "Repeat text", {"type": "object", "properties": {"text": {"type": "string"}}, "required": ["text"]})
    def echo(text):
        return text

    reply = json.loads(server.handle('{"jsonrpc": "2.0", "id": 1, "method": "tools/list"}'))
    assert reply["result"]["tools"][0]["name"] == "echo"

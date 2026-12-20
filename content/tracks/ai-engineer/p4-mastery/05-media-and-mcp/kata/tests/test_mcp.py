import json

import pytest

from mcp import McpServer


@pytest.fixture
def server():
    s = McpServer("weather", "1.2.0")

    @s.tool("forecast", "Forecast for a city", {"type": "object", "properties": {"city": {"type": "string"}, "days": {"type": "integer"}}, "required": ["city"]})
    def forecast(city, days=1):
        if city == "Atlantis":
            raise LookupError("unknown city Atlantis")
        return {"city": city, "days": days, "summary": "sunny"}

    @s.tool("echo", "Repeat text", {"type": "object", "properties": {"text": {"type": "string"}}, "required": ["text"]})
    def echo(text):
        return text

    return s


def call(server, method, params=None, request_id=1):
    message = {"jsonrpc": "2.0", "id": request_id, "method": method}
    if params is not None:
        message["params"] = params
    return json.loads(server.handle(json.dumps(message)))


def test_initialize_negotiates_the_protocol_version(server):
    reply = call(server, "initialize", {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "t", "version": "0"}})
    assert reply == {"jsonrpc": "2.0", "id": 1, "result": {
        "protocolVersion": "2025-06-18", "capabilities": {"tools": {}}, "serverInfo": {"name": "weather", "version": "1.2.0"}}}
    reply = call(server, "initialize", {"protocolVersion": "1999-01-01"}, request_id="abc")
    assert reply["id"] == "abc"
    assert reply["result"]["protocolVersion"] == "2025-11-25"


def test_ping_and_tools_list_in_registration_order(server):
    assert call(server, "ping") == {"jsonrpc": "2.0", "id": 1, "result": {}}
    tools = call(server, "tools/list")["result"]["tools"]
    assert [t["name"] for t in tools] == ["forecast", "echo"]
    assert tools[0]["inputSchema"]["required"] == ["city"]
    assert set(tools[1]) == {"name", "description", "inputSchema"}


def test_tool_results_are_text_content(server):
    result = call(server, "tools/call", {"name": "forecast", "arguments": {"city": "Recife", "days": 3}})["result"]
    assert result["isError"] is False
    assert json.loads(result["content"][0]["text"]) == {"city": "Recife", "days": 3, "summary": "sunny"}
    assert call(server, "tools/call", {"name": "echo", "arguments": {"text": "oi"}})["result"] == {
        "content": [{"type": "text", "text": "oi"}], "isError": False}


def test_tool_failures_are_results_the_model_can_read(server):
    failed = call(server, "tools/call", {"name": "forecast", "arguments": {"city": "Atlantis"}})["result"]
    assert failed == {"content": [{"type": "text", "text": "unknown city Atlantis"}], "isError": True}
    missing = call(server, "tools/call", {"name": "forecast", "arguments": {}})["result"]
    assert missing["isError"] is True
    assert "city" in missing["content"][0]["text"]


def test_protocol_errors_use_json_rpc_codes(server):
    assert call(server, "tools/call", {"name": "nope", "arguments": {}})["error"]["code"] == -32602
    assert call(server, "resources/list")["error"]["code"] == -32601
    assert json.loads(server.handle("{not json"))["error"]["code"] == -32700
    assert json.loads(server.handle("{not json"))["id"] is None
    wrong_version = json.loads(server.handle('{"jsonrpc": "1.0", "id": 5, "method": "ping"}'))
    assert (wrong_version["id"], wrong_version["error"]["code"]) == (5, -32600)
    assert json.loads(server.handle("[1, 2]"))["error"]["code"] == -32600


def test_notifications_never_get_a_reply(server):
    assert server.handle('{"jsonrpc": "2.0", "method": "notifications/initialized"}') is None
    assert server.handle('{"jsonrpc": "2.0", "method": "unknown/thing"}') is None

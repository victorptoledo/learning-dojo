"""A minimal MCP server core: JSON-RPC 2.0 over strings, with tools. See README.md."""

import json
from collections.abc import Callable

SUPPORTED_VERSIONS = ["2025-06-18", "2025-11-25"]


class McpServer:
    def __init__(self, name: str, version: str):
        self.name = name
        self.version = version
        self._tools: dict[str, tuple[dict, Callable]] = {}

    def tool(self, name: str, description: str, input_schema: dict):
        def register(function: Callable) -> Callable:
            self._tools[name] = ({"name": name, "description": description, "inputSchema": input_schema}, function)
            return function

        return register

    def handle(self, message: str) -> str | None:
        request = json.loads(message)
        if request["method"] == "ping":
            return json.dumps({"jsonrpc": "2.0", "id": request["id"], "result": {}})
        return None

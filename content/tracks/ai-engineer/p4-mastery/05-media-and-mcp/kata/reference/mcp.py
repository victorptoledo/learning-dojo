"""A minimal MCP server core: JSON-RPC 2.0 over strings, with tools. See README.md."""

import json
from collections.abc import Callable

SUPPORTED_VERSIONS = ["2025-06-18", "2025-11-25"]

PARSE_ERROR = -32700
INVALID_REQUEST = -32600
METHOD_NOT_FOUND = -32601
INVALID_PARAMS = -32602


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
        try:
            request = json.loads(message)
        except json.JSONDecodeError:
            return self._error(None, PARSE_ERROR, "Parse error")
        if not isinstance(request, dict):
            return self._error(None, INVALID_REQUEST, "Invalid request")
        request_id = request.get("id")
        is_notification = "id" not in request
        if request.get("jsonrpc") != "2.0" or not isinstance(request.get("method"), str):
            return None if is_notification else self._error(request_id, INVALID_REQUEST, "Invalid request")
        if is_notification:
            return None
        params = request.get("params", {})
        if not isinstance(params, dict):
            return self._error(request_id, INVALID_PARAMS, "params must be an object")
        method = request["method"]
        if method == "initialize":
            asked = params.get("protocolVersion")
            version = asked if asked in SUPPORTED_VERSIONS else SUPPORTED_VERSIONS[-1]
            return self._result(request_id, {
                "protocolVersion": version,
                "capabilities": {"tools": {}},
                "serverInfo": {"name": self.name, "version": self.version},
            })
        if method == "ping":
            return self._result(request_id, {})
        if method == "tools/list":
            return self._result(request_id, {"tools": [spec for spec, _ in self._tools.values()]})
        if method == "tools/call":
            return self._call(request_id, params)
        return self._error(request_id, METHOD_NOT_FOUND, f"Method not found: {method}")

    def _call(self, request_id, params: dict) -> str:
        name = params.get("name")
        if name not in self._tools:
            return self._error(request_id, INVALID_PARAMS, f"Unknown tool: {name}")
        arguments = params.get("arguments", {})
        if not isinstance(arguments, dict):
            return self._error(request_id, INVALID_PARAMS, "arguments must be an object")
        spec, function = self._tools[name]
        missing = [key for key in spec["inputSchema"].get("required", []) if key not in arguments]
        if missing:
            return self._result(request_id, self._content(f"Missing argument: {', '.join(missing)}", True))
        try:
            value = function(**arguments)
        except Exception as error:  # noqa: BLE001 - every tool failure goes back to the model
            return self._result(request_id, self._content(str(error), True))
        text = value if isinstance(value, str) else json.dumps(value)
        return self._result(request_id, self._content(text, False))

    @staticmethod
    def _content(text: str, is_error: bool) -> dict:
        return {"content": [{"type": "text", "text": text}], "isError": is_error}

    @staticmethod
    def _result(request_id, result: dict) -> str:
        return json.dumps({"jsonrpc": "2.0", "id": request_id, "result": result})

    @staticmethod
    def _error(request_id, code: int, message: str) -> str:
        return json.dumps({"jsonrpc": "2.0", "id": request_id, "error": {"code": code, "message": message}})

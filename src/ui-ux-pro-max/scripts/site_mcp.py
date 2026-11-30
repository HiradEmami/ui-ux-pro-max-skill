"""Expose a fixed local site-editing workspace over MCP stdio."""

import argparse
import json
import re
from pathlib import Path
import sys

from local_site_fields import MAX_BATCH_SIZE, MAX_PAGE_SIZE, MAX_PATH_DEPTH, MAX_TEXT_BYTES
import site_edit_workflow


_PROTOCOLS = ("2024-11-05", "2025-03-26", "2025-06-18", "2025-11-25")
_LEGACY_BATCH_PROTOCOLS = frozenset(_PROTOCOLS[:2])
_MAX_LINE_BYTES = 1024 * 1024
_VERSION_PATTERN = r"^[a-f0-9]{32}$"
_DOCUMENT = {"type": "string", "enum": ["config", "content"]}
_PATH = {
    "type": "array",
    "items": {"anyOf": [{"type": "string"}, {"type": "integer", "minimum": 0}]},
    "maxItems": MAX_PATH_DEPTH,
    "description": "Exact JSON object keys and zero-based array indices.",
}
_VERSION = {"type": "string", "pattern": _VERSION_PATTERN}


def _object(properties, *required):
    schema = {"type": "object", "properties": properties, "additionalProperties": False}
    if required:
        schema["required"] = list(required)
    return schema


_CHANGE = _object({
    "document": _DOCUMENT,
    "path": {**_PATH, "minItems": 1},
    "value": {
        "type": ["string", "number", "boolean", "null"],
        "description": f"Replacement of the same scalar type, with text up to {MAX_TEXT_BYTES} UTF-8 bytes.",
    },
}, "document", "path", "value")

# Tool routing is explicit. The client cannot select a function or a workspace.
_TOOLS = {
    "site_status": (
        "site_status", "Return the active local version, revision, and HTML path.",
        _object({}),
    ),
    "site_fields": (
        "site_fields", "Read a sparse page of editable fields in the active version.",
        _object({
            "document": _DOCUMENT,
            "path": _PATH,
            "offset": {"type": "integer", "minimum": 0},
            "limit": {"type": "integer", "minimum": 1, "maximum": MAX_PAGE_SIZE},
        }, "document"),
    ),
    "site_preview": (
        "preview_site", "Render typed field changes and return a review without activating it.",
        _object({
            "revision": _VERSION,
            "changes": {"type": "array", "items": _CHANGE, "minItems": 1, "maxItems": MAX_BATCH_SIZE},
        }, "revision", "changes"),
    ),
    "site_activate": (
        "activate_site", "Select a reviewed candidate as the active local version.",
        _object({"review_id": _VERSION}, "review_id"),
    ),
    "site_rollback": (
        "rollback_site", "Restore the previous local version from the specified active revision.",
        _object({"revision": _VERSION}, "revision"),
    ),
}
_JSON_TYPES = {
    "object": (dict,),
    "array": (list,),
    "string": (str,),
    "integer": (int,),
    "number": (int, float),
    "boolean": (bool,),
    "null": (type(None),),
}


def _validate_input(value, schema, field):
    """Validate the small set of JSON Schema keywords used by these five tools."""
    if "anyOf" in schema:
        if not any(type(value) in _JSON_TYPES[option["type"]]
                   and ("minimum" not in option or value >= option["minimum"])
                   for option in schema["anyOf"]):
            raise ValueError(f"{field} must be a string key or a nonnegative index.")
        return
    kind = schema["type"]
    allowed = [kind] if isinstance(kind, str) else kind
    if not any(type(value) in _JSON_TYPES[option] for option in allowed):
        raise ValueError(f"{field} must be " + " or ".join(allowed) + ".")
    if "enum" in schema and value not in schema["enum"]:
        raise ValueError(f"{field} must be one of " + ", ".join(schema["enum"]) + ".")
    if "pattern" in schema and not re.fullmatch(schema["pattern"], value):
        raise ValueError(f"{field} must be a valid local version or review ID.")
    if "minimum" in schema and value < schema["minimum"]:
        raise ValueError(f"{field} must be at least {schema['minimum']}.")
    if "maximum" in schema and value > schema["maximum"]:
        raise ValueError(f"{field} must be at most {schema['maximum']}.")
    if kind == "array":
        if not schema.get("minItems", 0) <= len(value) <= schema["maxItems"]:
            raise ValueError(f"{field} must have between {schema.get('minItems', 0)} "
                             f"and {schema['maxItems']} items.")
        for index, item in enumerate(value):
            _validate_input(item, schema["items"], f"{field}[{index}]")
    if kind == "object":
        properties = schema["properties"]
        missing = set(schema.get("required", ())) - value.keys()
        if missing:
            raise ValueError(f"{field} requires " + ", ".join(sorted(missing)) + ".")
        if value.keys() - properties.keys():
            raise ValueError(f"{field} contains unsupported arguments.")
        for key, item in value.items():
            _validate_input(item, properties[key], f"{field}.{key}")


class _RpcError(Exception):
    def __init__(self, code, message):
        super().__init__(message)
        self.code = code


def _error(request_id, code, message):
    return {"jsonrpc": "2.0", "id": request_id, "error": {"code": code, "message": message}}


def _json(value):
    return json.dumps(value, ensure_ascii=False, allow_nan=False, separators=(",", ":"))


def _object_pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate object key.")
        result[key] = value
    return result


def _read_message(record):
    value = json.loads(record.decode("utf-8"), object_pairs_hook=_object_pairs)
    # Python accepts escaped lone surrogates and non-finite JSON numbers.
    # Reject them before using fields in a response or passing them to the workflow.
    _json(value).encode("utf-8")
    return value


class _Session:
    def __init__(self, workspace):
        self.workspace = workspace
        self.protocol = None
        self.initialized = False

    def _initialize(self, params):
        if self.protocol is not None:
            raise _RpcError(-32600, "This MCP session has already been initialized.")
        protocol = params.get("protocolVersion")
        client = params.get("clientInfo")
        if (not isinstance(protocol, str) or not protocol or not isinstance(params.get("capabilities"), dict)
                or not isinstance(client, dict)
                or not all(isinstance(client.get(key), str) and client[key] for key in ("name", "version"))):
            raise _RpcError(-32602, "Initialize requires protocolVersion, capabilities, and clientInfo.")
        self.protocol = protocol if protocol in _PROTOCOLS else _PROTOCOLS[-1]
        return {
            "protocolVersion": self.protocol,
            "serverInfo": {"name": "uipro-local-site", "version": "1.0.0"},
            "capabilities": {"tools": {}},
        }

    def _call_tool(self, params):
        name, arguments = params.get("name"), params.get("arguments", {})
        if not isinstance(name, str) or not isinstance(arguments, dict) or params.keys() - {"name", "arguments"}:
            raise _RpcError(-32602, "Tool calls require a name and an optional arguments object.")
        if name not in _TOOLS:
            raise _RpcError(-32602, "Unknown site editing tool.")
        method, _, schema = _TOOLS[name]
        handler = getattr(site_edit_workflow, method)
        try:
            _validate_input(arguments, schema, name)
            result = handler(self.workspace, **arguments)
        except (OSError, ValueError, RecursionError) as error:
            return {"content": [{"type": "text", "text": str(error)[:1000]}], "isError": True}
        if not isinstance(result, dict):
            raise _RpcError(-32603, "The site workflow returned an invalid tool result.")
        response = {"content": [{"type": "text", "text": _json(result)}]}
        if self.protocol not in _LEGACY_BATCH_PROTOCOLS:
            response["structuredContent"] = result
        return response

    def _invoke(self, method, params):
        if method == "ping":
            return {}
        if method == "initialize":
            return self._initialize(params)
        if not self.initialized:
            raise _RpcError(-32002, "Initialize this MCP session before using tools.")
        if method == "tools/list":
            if params:
                raise _RpcError(-32602, "This tool list has no additional pages.")
            return {"tools": [
                {"name": name, "description": description, "inputSchema": schema}
                for name, (_, description, schema) in _TOOLS.items()
            ]}
        if method == "tools/call":
            return self._call_tool(params)
        raise _RpcError(-32601, "Method not found.")

    def _receive_one(self, message):
        if not isinstance(message, dict) or message.get("jsonrpc") != "2.0":
            return _error(None, -32600, "Invalid JSON-RPC request.")
        request_id = message.get("id")
        has_id = "id" in message
        if has_id and type(request_id) not in (str, int):
            return _error(None, -32600, "Request ID must be a string or integer.")
        method = message.get("method")
        if "method" not in message and has_id and ("result" in message or "error" in message):
            return None  # This server does not issue requests to the client.
        if not isinstance(method, str) or not method or "result" in message or "error" in message:
            return _error(request_id, -32600, "Invalid JSON-RPC request.")
        params = message.get("params", {})
        if not has_id:
            if method == "notifications/initialized" and self.protocol is not None and isinstance(params, dict):
                self.initialized = True
            return None  # Notifications never run editing tools or receive replies.
        if not isinstance(params, dict) or ("_meta" in params and not isinstance(params["_meta"], dict)):
            return _error(request_id, -32602, "Parameters must be an object.")
        if "_meta" in params:
            params = {key: value for key, value in params.items() if key != "_meta"}
        try:
            return {"jsonrpc": "2.0", "id": request_id, "result": self._invoke(method, params)}
        except _RpcError as error:
            return _error(request_id, error.code, str(error))
        except Exception:
            return _error(request_id, -32603, "The local site tool could not complete the request.")

    def receive(self, message):
        if not isinstance(message, list):
            return self._receive_one(message)
        if not message or self.protocol not in (None, *_LEGACY_BATCH_PROTOCOLS):
            return _error(None, -32600, "This MCP session does not accept this batch.")
        responses = []
        for item in message:
            response = self._receive_one(item)
            if response is not None:
                responses.append(response)
        return responses or None


def _send(destination, message):
    destination.write((_json(message) + "\n").encode("utf-8"))
    destination.flush()


def serve(workspace, source, destination):
    """Read and answer bounded, newline-delimited messages on binary streams."""
    session = _Session(workspace)
    while record := source.readline(_MAX_LINE_BYTES + 1):
        if len(record) > _MAX_LINE_BYTES:
            while record and not record.endswith(b"\n"):
                record = source.readline(_MAX_LINE_BYTES + 1)
            response = _error(None, -32700, "MCP message exceeds the line size limit.")
        elif not record.endswith(b"\n"):
            response = _error(None, -32700, "MCP messages must end with a newline.")
        else:
            try:
                message = _read_message(record)
            except (UnicodeError, ValueError, RecursionError):
                response = _error(None, -32700, "Invalid UTF-8 JSON message.")
            else:
                response = session.receive(message)
        if response is not None:
            _send(destination, response)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    init = commands.add_parser("init", help="Copy a seed data folder into a new local editing workspace.")
    init.add_argument("--data-dir", type=Path, required=True)
    start = commands.add_parser("serve", help="Run the MCP server on stdin and stdout.")
    for command in (init, start):
        command.add_argument("--workspace", type=Path, required=True)
    args = parser.parse_args()
    try:
        if args.command == "init":
            _send(sys.stdout.buffer, site_edit_workflow.initialize_site(args.data_dir, args.workspace))
        else:
            serve(args.workspace, sys.stdin.buffer, sys.stdout.buffer)
    except BrokenPipeError:
        return
    except (OSError, ValueError, RecursionError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()

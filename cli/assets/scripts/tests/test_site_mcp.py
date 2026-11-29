"""Verify the local editor's MCP framing, lifecycle, and tool routing."""

from io import BytesIO
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch


sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import site_mcp


_WORKSPACE = Path("configured site workspace")
_REVISION = "a" * 32
_REVIEW = "b" * 32
_TOOL_NAMES = ["site_status", "site_fields", "site_preview", "site_activate", "site_rollback"]


def request(request_id, method, params=None):
    message = {"jsonrpc": "2.0", "id": request_id, "method": method}
    if params is not None:
        message["params"] = params
    return message


def ready(protocol="2025-11-25"):
    return [
        request(10, "initialize", {
            "protocolVersion": protocol,
            "capabilities": {},
            "clientInfo": {"name": "test client", "version": "1.0"},
        }),
        {"jsonrpc": "2.0", "method": "notifications/initialized"},
    ]


def tool(request_id, name, arguments=None):
    params = {"name": name}
    if arguments is not None:
        params["arguments"] = arguments
    return request(request_id, "tools/call", params)


def exchange(*messages):
    payload = b"".join(
        item if isinstance(item, bytes) else (json.dumps(item, ensure_ascii=False) + "\n").encode("utf-8")
        for item in messages
    )
    output = BytesIO()
    site_mcp.serve(_WORKSPACE, BytesIO(payload), output)
    return [json.loads(line) for line in output.getvalue().splitlines()]


class SiteMcpTests(unittest.TestCase):
    def test_handshake_and_stable_tools(self):
        initialize, initialized = ready("2099-09-09")
        ping, session, too_early, listed = exchange(
            request("1", "ping"),
            initialize,
            request(2, "tools/list"),
            initialized,
            request(3, "tools/list", {"_meta": {"progressToken": 7}}),
        )
        self.assertEqual(ping, {"jsonrpc": "2.0", "id": "1", "result": {}})
        self.assertEqual(session["result"]["protocolVersion"], "2025-11-25")
        self.assertEqual(session["result"]["capabilities"], {"tools": {}})
        self.assertEqual(too_early["error"]["code"], -32002)
        tools = listed["result"]["tools"]
        self.assertEqual([item["name"] for item in tools], _TOOL_NAMES)
        self.assertTrue(all(item["inputSchema"]["additionalProperties"] is False for item in tools))

    @patch("site_mcp.site_edit_workflow.rollback_site")
    @patch("site_mcp.site_edit_workflow.activate_site")
    @patch("site_mcp.site_edit_workflow.preview_site")
    @patch("site_mcp.site_edit_workflow.site_fields")
    @patch("site_mcp.site_edit_workflow.site_status")
    def test_routes_typed_arguments_and_utf8_results(self, status, fields, preview, activate, rollback):
        field = {"path": ["pages", "home", 0, "title"], "value": "عنوان جدید"}
        changes = [{"document": "content", **field}]
        status.return_value = {"revision": _REVISION}
        fields.return_value = {"fields": [field]}
        preview.return_value = {"review_id": _REVIEW}
        activate.return_value = {"revision": _REVISION}
        rollback.return_value = {"revision": _REVISION}
        responses = exchange(
            *ready(),
            tool(1, "site_status"),
            tool(2, "site_fields", {"document": "content", "path": ["pages", "home"], "offset": 0, "limit": 4}),
            tool(3, "site_preview", {"revision": _REVISION, "changes": changes}),
            tool(4, "site_activate", {"review_id": _REVIEW}),
            tool(5, "site_rollback", {"revision": _REVISION}),
        )
        status.assert_called_once_with(_WORKSPACE)
        fields.assert_called_once_with(_WORKSPACE, document="content", path=["pages", "home"], offset=0, limit=4)
        preview.assert_called_once_with(_WORKSPACE, revision=_REVISION, changes=changes)
        activate.assert_called_once_with(_WORKSPACE, review_id=_REVIEW)
        rollback.assert_called_once_with(_WORKSPACE, revision=_REVISION)
        results = [response["result"] for response in responses[1:]]
        self.assertEqual(results[1]["structuredContent"]["fields"], [field])
        self.assertIn("عنوان جدید", results[1]["content"][0]["text"])
        for result in results:
            self.assertEqual(json.loads(result["content"][0]["text"]), result["structuredContent"])

    @patch("site_mcp.site_edit_workflow.site_fields", return_value={"fields": []})
    def test_legacy_batch_and_newer_one_message_framing(self, fields):
        calls = [tool(1, "site_fields", {"document": "config"}), request(2, "ping")]
        initialize, batch = exchange(*ready("2025-03-26"), calls)
        self.assertEqual(initialize["result"]["protocolVersion"], "2025-03-26")
        self.assertEqual([item["id"] for item in batch], [1, 2])
        self.assertNotIn("structuredContent", batch[0]["result"])
        self.assertEqual(json.loads(batch[0]["result"]["content"][0]["text"]), {"fields": []})
        _, batch_error = exchange(*ready(), calls)
        self.assertEqual(batch_error["error"]["code"], -32600)
        fields.assert_called_once_with(_WORKSPACE, document="config")

    @patch("site_mcp.site_edit_workflow.activate_site")
    @patch("site_mcp.site_edit_workflow.preview_site")
    @patch("site_mcp.site_edit_workflow.site_status", side_effect=ValueError("Uninitialized workspace."))
    def test_notifications_and_invalid_calls_cannot_activate_a_version(self, status, preview, activate):
        notification = tool(None, "site_activate", {"review_id": _REVIEW})
        del notification["id"]
        responses = exchange(
            *ready(),
            notification,
            tool(1, "site_activate", {"review_id": _REVIEW, "workspace": "elsewhere"}),
            tool(2, "site_preview", {"revision": _REVISION, "changes": [
                {"document": "content", "path": [True], "value": "invalid"},
            ]}),
            tool(3, "site_activate", {"review_id": "../outside"}),
            tool(4, "site_publish"),
            request(5, "unavailable"),
            tool(6, "site_status"),
        )
        self.assertEqual([response["id"] for response in responses], [10, 1, 2, 3, 4, 5, 6])
        self.assertTrue(all(response["result"]["isError"] for response in responses[1:4]))
        self.assertEqual(responses[4]["error"]["code"], -32602)
        self.assertEqual(responses[5]["error"]["code"], -32601)
        error = responses[6]["result"]
        self.assertTrue(error["isError"])
        self.assertEqual(error["content"][0]["text"], "Uninitialized workspace.")
        preview.assert_not_called()
        activate.assert_not_called()
        status.assert_called_once_with(_WORKSPACE)

    @patch("site_mcp._MAX_LINE_BYTES", 512)
    def test_malformed_and_oversized_input_recovers_at_the_next_line(self):
        responses = exchange(
            b'\xff\n',
            b'{"jsonrpc":"2.0","id":1,"id":2,"method":"ping"}\n',
            b'{"jsonrpc":"2.0","id":"\\ud800","method":"ping"}\n',
            b'{"jsonrpc":"2.0","id":1,"params":{"n":1e999},"method":"ping"}\n',
            b'x' * 1200 + b'\n',
            request(True, "ping"),
            request(3, "ping"),
        )
        self.assertEqual([item["error"]["code"] for item in responses[:-1]], [-32700] * 5 + [-32600])
        self.assertEqual(responses[-1], {"jsonrpc": "2.0", "id": 3, "result": {}})


if __name__ == "__main__":
    unittest.main()

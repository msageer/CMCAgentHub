"""Minimal Streamable HTTP MCP client for CMC Skill Hub.

This client intentionally has no third-party runtime dependency so it can run in
small CLI-agent environments. It supports the MCP calls needed by this starter:
initialize, tools/list, and tools/call.
"""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from dataclasses import dataclass
from typing import Any


DEFAULT_ENDPOINT = "https://mcp.coinmarketcap.com/skill-hub/stream"
DEFAULT_PROTOCOL_VERSION = "2025-06-18"


class McpError(RuntimeError):
    """Raised when the MCP server or transport returns an error."""


@dataclass(slots=True)
class CmcSkillHubClient:
    """Small Streamable HTTP MCP client for CMC Skill Hub."""

    api_key: str
    endpoint: str = DEFAULT_ENDPOINT
    timeout_sec: int = 300
    session_id: str | None = None
    _next_id: int = 1

    @classmethod
    def from_env(cls) -> "CmcSkillHubClient":
        """Build a client from CMC_MCP_API_KEY and optional endpoint env vars."""
        api_key = os.getenv("CMC_MCP_API_KEY")
        if not api_key:
            raise McpError("CMC_MCP_API_KEY is required in the environment")
        endpoint = os.getenv("CMC_MCP_ENDPOINT", DEFAULT_ENDPOINT)
        timeout = int(os.getenv("CMC_MCP_TIMEOUT_SEC", "300"))
        return cls(api_key=api_key, endpoint=endpoint, timeout_sec=timeout)

    def initialize(self) -> dict[str, Any]:
        """Initialize the MCP session and store the returned session id, if any."""
        return self._request(
            "initialize",
            {
                "protocolVersion": DEFAULT_PROTOCOL_VERSION,
                "capabilities": {},
                "clientInfo": {"name": "cmc-agent-hub-agent", "version": "0.1.0"},
            },
        )

    def list_tools(self) -> list[dict[str, Any]]:
        """Return tools exposed by the CMC Skill Hub MCP server."""
        result = self._request("tools/list", {})
        return list(result.get("tools", []))

    def call_tool(self, name: str, arguments: dict[str, Any]) -> Any:
        """Call an MCP tool by name with JSON arguments."""
        result = self._request("tools/call", {"name": name, "arguments": arguments})
        if result.get("isError"):
            raise McpError(json.dumps(result, ensure_ascii=False))
        return result.get("content", result)

    def find_skill(self, query: str) -> Any:
        """Find CMC Skill Hub skills matching a natural-language query."""
        return self.call_tool("find_skill", {"query": query})

    def execute_skill(self, unique_name: str, parameters: dict[str, Any]) -> Any:
        """Execute a CMC Skill Hub skill by unique name."""
        return self.call_tool(
            "execute_skill",
            {"unique_name": unique_name, "parameters": parameters},
        )

    def _request(self, method: str, params: dict[str, Any]) -> dict[str, Any]:
        request_id = self._next_id
        self._next_id += 1
        payload = {"jsonrpc": "2.0", "id": request_id, "method": method, "params": params}
        headers = {
            "Accept": "application/json, text/event-stream",
            "Content-Type": "application/json",
            "X-CMC-MCP-API-KEY": self.api_key,
        }
        if self.session_id:
            headers["Mcp-Session-Id"] = self.session_id

        request = urllib.request.Request(
            self.endpoint,
            data=json.dumps(payload).encode("utf-8"),
            headers=headers,
            method="POST",
        )
        try:
            with urllib.request.urlopen(request, timeout=self.timeout_sec) as response:
                self.session_id = response.headers.get("mcp-session-id", self.session_id)
                body = response.read().decode("utf-8")
                content_type = response.headers.get("content-type", "")
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")
            raise McpError(f"HTTP {exc.code}: {detail}") from exc
        except urllib.error.URLError as exc:
            raise McpError(f"transport error: {exc.reason}") from exc

        message = _parse_response_body(body, content_type)
        if "error" in message:
            raise McpError(json.dumps(message["error"], ensure_ascii=False))
        return dict(message.get("result", {}))


def _parse_response_body(body: str, content_type: str) -> dict[str, Any]:
    """Parse JSON or Streamable HTTP text/event-stream response framing."""
    if "text/event-stream" not in content_type:
        return json.loads(body)

    data_lines: list[str] = []
    for line in body.splitlines():
        if line.startswith("data:"):
            data_lines.append(line.removeprefix("data:").strip())
    if not data_lines:
        raise McpError("empty Streamable HTTP event response")
    return json.loads("\n".join(data_lines))

"""Runtime decisions from the ProofAgent Nano MCP server."""

import json
from datetime import datetime, timezone

import httpx

NANO_MCP_URL = "https://nano.proofagent.ai/mcp"
CHECK_USER = "check_user_message"
CHECK_TOOL = "check_tool_call"
CHECK_RESULT = "check_tool_result"
CHECK_REPLY = "check_reply"
ALLOWED = {"ALLOW", "ALLOW_MASKED"}
DENIED = {"BLOCK", "NEEDS_REVIEW", "HOLD_FOR_HUMAN"}


def nano_http_client(headers=None, timeout=None, auth=None):
    # A redirected POST could disclose content to a different service.
    return httpx.AsyncClient(headers=headers, timeout=timeout, auth=auth, follow_redirects=False)


class GuardrailStop(Exception):
    def __init__(self, action):
        self.action = action


class NanoGuardrail:
    def __init__(self, session):
        self.session = session
        self.decisions = []

    def record(self, check, action, **details):
        self.decisions.append({
            "node": "proofagent", "check": check, "status": action,
            "timestamp": datetime.now(timezone.utc).isoformat(), **details,
        })

    async def check(self, check, arguments, *, tool=None):
        details = {"source_tool": tool} if tool else {}
        try:
            response = await self.session.call_tool(check, arguments)
            if response.isError:
                raise ValueError("Nano returned a tool error")
            verdict = response.structuredContent
            if verdict is None:
                verdict = json.loads(next(item.text for item in response.content if item.type == "text"))
            action = verdict["action"]
            if action not in ALLOWED | DENIED:
                raise ValueError("Unknown Nano action")
        except Exception:
            self.record(check, "UNAVAILABLE", **details)
            raise GuardrailStop("UNAVAILABLE") from None

        # Nano can return a verdict for only the first 2,000 tokens.
        warning_fields = ("warning", "warnings")
        if any(
            term in str(verdict.get(field, "")).lower()
            for field in warning_fields
            for term in ("truncat", "too long", "first 2,000", "first 2000")
        ):
            self.record(check, "INCOMPLETE", **details)
            raise GuardrailStop("INCOMPLETE")

        self.record(check, action, **details)
        if action in DENIED:
            raise GuardrailStop(action)
        return verdict.get("use_this")

    async def text(self, check, text):
        checked = await self.check(check, {"text": text})
        if not isinstance(checked, str) or not checked.strip():
            self.record(check, "INVALID_RESPONSE")
            raise GuardrailStop("INVALID_RESPONSE")
        return checked

    async def checked_json(self, check, tool, field, value):
        checked = await self.check(check, {"tool": tool, field: value}, tool=tool)
        try:
            if isinstance(checked, str):
                checked = json.loads(checked)
            if not same_json_shape(value, checked):
                raise ValueError("Nano changed the tool data schema")
        except (ValueError, TypeError):
            self.record(check, "INVALID_RESPONSE", source_tool=tool)
            raise GuardrailStop("INVALID_RESPONSE") from None
        return checked

    async def arguments(self, tool, arguments):
        return await self.checked_json(CHECK_TOOL, tool, "arguments", arguments)

    async def result(self, tool, result):
        # Scan rows separately so a long catalog response cannot crowd out later rows.
        rows = [
            await self.checked_json(CHECK_RESULT, tool, "result", row)
            for row in result["results"]
        ]
        if not rows:
            await self.checked_json(CHECK_RESULT, tool, "result", [])
        return {"results": rows, "count": len(rows), "request_id": result.get("request_id")}


def same_json_shape(original, checked):
    """Accept masked text while preserving the catalog's typed fields."""
    if type(original) is not type(checked):
        return False
    if isinstance(original, dict):
        return original.keys() == checked.keys() and all(
            same_json_shape(value, checked[key]) for key, value in original.items()
        )
    if isinstance(original, list):
        return len(original) == len(checked) and all(
            same_json_shape(before, after) for before, after in zip(original, checked)
        )
    return isinstance(original, str) or original == checked

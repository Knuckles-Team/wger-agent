"""Explicit effect declarations on the served account tools.

The branch adds the condensed ``wger_user`` tool, which the SDK serves as one
tool per action. This test builds the connector offline, enumerates the tools
it really serves and checks each touched tool against the explicit table
below: the two admin write actions must carry the SDK's explicit destructive
declaration, and the two reads must stay read-only. The upstream serves the
token owner's profile only, so no Api method backs an account action: the
declaration sits on the tool function itself, and the served ``confirm``
argument is only the second approval layer.
"""

from __future__ import annotations

import asyncio
import secrets
from typing import Any

import pytest
from fastmcp import FastMCP
from scion_sdk.connector import build_server
from scion_sdk.mcp.destructive import declared_destructive_actions
from scion_sdk.mcp.tool_surface import registered_tools

from wger_agent.api.api_client_user_system import Api
from wger_agent.api_client import WgerApi
from wger_agent.mcp.tools import register_user_tools

PACKAGE = "wger_agent"

#: Every account tool this branch adds or changes, by served name:
#: (effect class, action). The table is explicit; the test never relies on a
#: tool-name token to decide an effect.
EFFECTS: dict[str, tuple[str, str]] = {
    "wger_user_find_user": ("read", "find_user"),
    "wger_user_describe_account_model": ("read", "describe_account_model"),
    "wger_user_ensure_user": ("write", "ensure_user"),
    "wger_user_set_user_state": ("write", "set_user_state"),
}

_TRANSPORT_METHODS = ("get", "post", "put", "patch", "delete")


def _served_tools() -> dict[str, Any]:
    """The tools the connector serves, from one offline server build."""

    async def _listed() -> dict[str, Any]:
        _, mcp = build_server(
            PACKAGE,
            command_args=["--transport", "stdio", "--auth-type", "none"],
        )
        return {tool.name: tool for tool in await mcp.list_tools()}

    return asyncio.run(_listed())


def _registered_account_tool():
    """The account tool as registered, before the SDK splits it per action."""
    probe = FastMCP("account-effect-probe")
    register_user_tools(probe)
    return registered_tools(probe)["wger_user"]


# spec: CONN-WGER-AGENT-CONNECTOR-CONTENT-R021
@pytest.mark.spec("CONN-WGER-AGENT-CONNECTOR-CONTENT-R021")
def test_touched_account_tools_carry_their_declared_effects() -> None:
    served = _served_tools()
    assert set(EFFECTS) <= set(served)

    for name, (effect, _action) in sorted(EFFECTS.items()):
        annotations = served[name].annotations
        assert annotations is not None
        if effect == "read":
            assert annotations.read_only_hint is True
            assert annotations.destructive_hint is False
        else:
            assert annotations.read_only_hint is False
            assert annotations.destructive_hint is True

    assert served["wger_user_find_user"].annotations.read_only_hint is True
    assert served["wger_user_describe_account_model"].annotations.read_only_hint is True
    assert served["wger_user_ensure_user"].annotations.destructive_hint is True
    assert served["wger_user_set_user_state"].annotations.destructive_hint is True

    # The upstream has no account operation, so no Api method backs an
    # action: the declaration sits on the tool function itself, and the
    # served confirm argument is only the second approval layer.
    assert not hasattr(Api, "ensure_user")
    assert not hasattr(Api, "set_user_state")

    fn = _registered_account_tool().fn
    assert declared_destructive_actions(fn) == frozenset(
        {"ensure_user", "set_user_state"}
    )


def test_an_unapproved_admin_write_changes_nothing(
    mock_requests_session, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.delenv("SCION_ALLOW_DESTRUCTIVE", raising=False)
    client = WgerApi(
        base_url="https://wger.example.test", token=secrets.token_urlsafe(16)
    )
    for method in _TRANSPORT_METHODS:
        getattr(mock_requests_session, method).reset_mock()

    tool = _registered_account_tool()
    result = asyncio.run(tool.fn(action="ensure_user", client=client))

    # The approval gate answers before the action runs: nothing is sent and
    # nothing changes; the declared refusal only answers an approved call.
    assert result == {"cancelled": True, "operation": "ensure_user"}
    for method in _TRANSPORT_METHODS:
        getattr(mock_requests_session, method).assert_not_called()

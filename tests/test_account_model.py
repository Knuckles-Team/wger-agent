"""The account operations of the wger user system answer typed refusals."""

from __future__ import annotations

import pytest
from scion_sdk.exceptions import RefusalError

from wger_agent.api_client import WgerApi
from wger_agent.mcp.tools import _USER_ACTIONS

_TRANSPORT_METHODS = ("get", "post", "put", "patch", "delete")


# spec: CONN-WGER-AGENT-CONNECTOR-CONTENT-R021
@pytest.mark.spec("CONN-WGER-AGENT-CONNECTOR-CONTENT-R021")
def test_admin_account_actions_refuse_not_supported_upstream_without_a_request(
    mock_requests_session,
) -> None:
    client = WgerApi(base_url="https://wger.example.test", token="test-token-only")
    for method in _TRANSPORT_METHODS:
        getattr(mock_requests_session, method).reset_mock()

    expected = {
        "find_user": "first_sign_in",
        "ensure_user": "first_sign_in",
        "set_user_state": "identity_group",
    }
    for action, alternative in expected.items():
        with pytest.raises(RefusalError) as excinfo:
            _USER_ACTIONS[action](client)
        assert excinfo.value.reason == "NOT_SUPPORTED_UPSTREAM"
        assert f"alternative: {alternative}" in str(excinfo.value)
        for method in _TRANSPORT_METHODS:
            getattr(mock_requests_session, method).assert_not_called()

"""The account operations of the wger user system: typed refusals and the closed account model."""

from __future__ import annotations

import secrets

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
    client = WgerApi(
        base_url="https://wger.example.test", token=secrets.token_urlsafe(16)
    )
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


# spec: CONN-WGER-AGENT-CONNECTOR-CONTENT-R022
@pytest.mark.spec("CONN-WGER-AGENT-CONNECTOR-CONTENT-R022")
def test_describe_account_model_is_closed_and_holds_no_user_data(
    mock_requests_session,
) -> None:
    client = WgerApi(
        base_url="https://wger.example.test", token=secrets.token_urlsafe(16)
    )

    record = _USER_ACTIONS["describe_account_model"](client).model_dump()
    fields = {"lookup", "create", "disable", "provisioning", "own_profile_readable"}
    assert set(record) == fields
    assert record["lookup"] is False
    assert record["create"] is False
    assert record["disable"] is False
    assert record["provisioning"] == "first_sign_in"
    # The token's own profile read succeeds here, so the record says so.
    assert record["own_profile_readable"] is True
    # The record holds no user list, token or e-mail.
    assert "token" not in str(record).lower()
    assert "@" not in str(record)

    # A failing profile read answers false instead of an error.
    def fail_profile() -> dict:
        raise ConnectionError("the profile read failed")

    client.get_user_profile = fail_profile
    failed = _USER_ACTIONS["describe_account_model"](client).model_dump()
    assert failed["own_profile_readable"] is False

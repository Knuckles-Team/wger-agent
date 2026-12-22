"""Every served tool has its declared effect, and the configuration reads are closed.

The two tables name every served tool, so a new, renamed or reclassified tool
fails here until a person has decided what it does.
"""

from __future__ import annotations

import asyncio
import json
import secrets
from typing import Any
from unittest.mock import MagicMock, patch

import pytest
from fastmcp import Client
from mcp.shared.exceptions import MCPError
from scion_sdk.connector import build_server
from scion_sdk.mcp.destructive import is_declared_destructive
from scion_sdk.mcp.tool_surface import registered_tools

from wger_agent.api_client import WgerApi
from wger_agent.tool_effects import declare_operations

READS = frozenset(
    {
        "wger_get_day",
        "wger_get_days",
        "wger_get_deletion_log",
        "wger_get_equipment",
        "wger_get_equipment_item",
        "wger_get_exercise",
        "wger_get_exercise_aliases",
        "wger_get_exercise_categories",
        "wger_get_exercise_category",
        "wger_get_exercise_comments",
        "wger_get_exercise_image",
        "wger_get_exercise_images",
        "wger_get_exercise_info",
        "wger_get_exercise_infos",
        "wger_get_exercise_translations",
        "wger_get_exercise_videos",
        "wger_get_exercises",
        "wger_get_gallery",
        "wger_get_ingredient",
        "wger_get_ingredient_images",
        "wger_get_ingredient_info",
        "wger_get_ingredient_weight_units",
        "wger_get_ingredients",
        "wger_get_languages",
        "wger_get_licenses",
        "wger_get_max_repetitions_configs",
        "wger_get_max_rest_configs",
        "wger_get_max_rir_configs",
        "wger_get_max_sets_configs",
        "wger_get_max_weight_configs",
        "wger_get_meal",
        "wger_get_meal_item",
        "wger_get_meal_items",
        "wger_get_meals",
        "wger_get_measurement",
        "wger_get_measurement_categories",
        "wger_get_measurement_category",
        "wger_get_measurements",
        "wger_get_muscle",
        "wger_get_muscles",
        "wger_get_nutrition_diary",
        "wger_get_nutrition_plan",
        "wger_get_nutrition_plan_info",
        "wger_get_nutrition_plans",
        "wger_get_public_templates",
        "wger_get_repetition_units",
        "wger_get_repetitions_configs",
        "wger_get_rest_configs",
        "wger_get_rir_configs",
        "wger_get_routine",
        "wger_get_routines",
        "wger_get_sets_configs",
        "wger_get_slot",
        "wger_get_slot_entries",
        "wger_get_slot_entry",
        "wger_get_slots",
        "wger_get_template",
        "wger_get_templates",
        "wger_get_trophies",
        "wger_get_user_profile",
        "wger_get_user_statistics",
        "wger_get_user_trophies",
        "wger_get_variations",
        "wger_get_weight_config",
        "wger_get_weight_configs",
        "wger_get_weight_entries",
        "wger_get_weight_entry",
        "wger_get_weight_unit_settings",
        "wger_get_weight_units",
        "wger_get_workout_log",
        "wger_get_workout_logs",
        "wger_get_workout_session",
        "wger_get_workout_sessions",
        "wger_search_exercises",
        "wger_user_describe_account_model",
        "wger_user_find_user",
    }
)

WRITES = frozenset(
    {
        "wger_create_day",
        "wger_create_max_repetitions_config",
        "wger_create_max_rest_config",
        "wger_create_max_rir_config",
        "wger_create_max_sets_config",
        "wger_create_max_weight_config",
        "wger_create_meal",
        "wger_create_meal_item",
        "wger_create_measurement",
        "wger_create_measurement_category",
        "wger_create_nutrition_diary_entry",
        "wger_create_nutrition_plan",
        "wger_create_repetitions_config",
        "wger_create_rest_config",
        "wger_create_rir_config",
        "wger_create_routine",
        "wger_create_sets_config",
        "wger_create_slot",
        "wger_create_slot_entry",
        "wger_create_weight_config",
        "wger_create_weight_entry",
        "wger_create_workout_log",
        "wger_create_workout_session",
        "wger_delete_day",
        "wger_delete_meal",
        "wger_delete_meal_item",
        "wger_delete_measurement",
        "wger_delete_measurement_category",
        "wger_delete_nutrition_diary_entry",
        "wger_delete_nutrition_plan",
        "wger_delete_repetitions_config",
        "wger_delete_rest_config",
        "wger_delete_rir_config",
        "wger_delete_routine",
        "wger_delete_sets_config",
        "wger_delete_slot",
        "wger_delete_slot_entry",
        "wger_delete_weight_config",
        "wger_delete_weight_entry",
        "wger_delete_workout_log",
        "wger_delete_workout_session",
        "wger_ingest_exercises",
        "wger_ingest_nutrition_plans",
        "wger_ingest_routines",
        "wger_ingest_workout_sessions",
        "wger_update_day",
        "wger_update_meal",
        "wger_update_meal_item",
        "wger_update_measurement",
        "wger_update_nutrition_plan",
        "wger_update_repetitions_config",
        "wger_update_rest_config",
        "wger_update_rir_config",
        "wger_update_routine",
        "wger_update_sets_config",
        "wger_update_slot",
        "wger_update_slot_entry",
        "wger_update_user_profile",
        "wger_update_weight_config",
        "wger_update_weight_entry",
        "wger_update_workout_log",
        "wger_update_workout_session",
        "wger_user_ensure_user",
        "wger_user_set_user_state",
    }
)

CONFIG_PAGES = (
    "wger_get_max_repetitions_configs",
    "wger_get_max_rest_configs",
    "wger_get_max_rir_configs",
    "wger_get_max_sets_configs",
    "wger_get_max_weight_configs",
    "wger_get_repetitions_configs",
    "wger_get_rest_configs",
    "wger_get_rir_configs",
    "wger_get_sets_configs",
    "wger_get_weight_configs",
)
CONFIG_FIELDS = {
    "id",
    "slot_entry",
    "iteration",
    "value",
    "operation",
    "step",
    "repeat",
    "requirements",
}


@pytest.fixture
def session() -> MagicMock:
    """The HTTP session under the real client, which records every request."""
    return MagicMock()


@pytest.fixture
def server(session: MagicMock, monkeypatch: pytest.MonkeyPatch) -> Any:
    """The real connector over a client whose HTTP session is replaced."""
    monkeypatch.delenv("SCION_ALLOW_DESTRUCTIVE", raising=False)
    with patch("wger_agent.api.api_client_base.requests.Session", return_value=session):
        client = WgerApi(base_url="https://wger.example.test")
    client.session = session
    session.reset_mock()
    monkeypatch.setattr("wger_agent.auth._client", client)
    return build_server("wger_agent", command_args=[])[1]


def _call(server: Any, tool: str, arguments: dict[str, Any]) -> Any:
    async def call() -> Any:
        async with Client(server) as client:
            return await client.call_tool(tool, arguments)

    return asyncio.run(call())


# spec: CONN-WGER-AGENT-CONNECTOR-CONTENT-R023
@pytest.mark.spec("CONN-WGER-AGENT-CONNECTOR-CONTENT-R023")
def test_every_served_tool_has_its_declared_effect(server: Any) -> None:
    served = registered_tools(server)
    assert set(served) == READS | WRITES
    assert not READS & WRITES
    for name, tool in served.items():
        write = name in WRITES
        assert tool.annotations.destructive_hint is write, name
        assert tool.annotations.read_only_hint is not write, name
        if write:
            assert "confirm" in tool.parameters["properties"], name
            assert is_declared_destructive(tool.fn), name
        method = getattr(WgerApi, name.removeprefix("wger_"), None)
        if method is not None:
            assert is_declared_destructive(method) is write, name
            assert (method.__http_method__ != "GET") is write, name


# spec: CONN-WGER-AGENT-CONNECTOR-CONTENT-R023
@pytest.mark.spec("CONN-WGER-AGENT-CONNECTOR-CONTENT-R023")
@pytest.mark.parametrize(
    ("tool", "arguments"),
    [
        ("wger_create_meal", {"plan": 1}),
        ("wger_update_user_profile", {"age": 40}),
        ("wger_delete_routine", {"routine_id": 1}),
        ("wger_ingest_exercises", {}),
        ("wger_ingest_routines", {}),
        ("wger_ingest_workout_sessions", {}),
        ("wger_ingest_nutrition_plans", {}),
    ],
)
def test_an_unconfirmed_write_sends_no_request(
    server: Any, session: MagicMock, tool: str, arguments: dict[str, Any]
) -> None:
    with pytest.raises(MCPError, match="approval_required"):
        _call(server, tool, arguments)
    assert session.method_calls == []


# spec: CONN-WGER-AGENT-CONNECTOR-CONTENT-R023
@pytest.mark.spec("CONN-WGER-AGENT-CONNECTOR-CONTENT-R023")
def test_a_method_that_sends_nothing_is_refused() -> None:
    """A new operation cannot be composed without a verb the module can read."""

    class Base:
        pass

    class Silent(Base):
        def update_nothing(self) -> None:
            return None

    with pytest.raises(TypeError, match="update_nothing"):
        declare_operations(Silent, base=Base)


# spec: CONN-WGER-AGENT-CONNECTOR-CONTENT-R024
@pytest.mark.spec("CONN-WGER-AGENT-CONNECTOR-CONTENT-R024")
@pytest.mark.parametrize("tool", [*CONFIG_PAGES, "wger_get_weight_config"])
def test_a_config_read_serves_only_its_known_fields(
    server: Any, session: MagicMock, tool: str
) -> None:
    minted = secrets.token_hex(16)
    record = {
        "id": 7,
        "slot_entry": 3,
        "iteration": 2,
        "value": "2.50",
        "operation": "+",
        "step": "abs",
        "repeat": True,
        "requirements": {"rules": ["weight"], "extra": minted},
        "api_token": minted,
    }
    page = {"count": 1, "next": None, "previous": None, "results": [record]}
    single = tool == "wger_get_weight_config"
    session.get.return_value.json.return_value = record if single else page
    result = _call(server, tool, {"config_id": 7} if single else {})

    schema = registered_tools(server)[tool].output_schema
    assert schema["additionalProperties"] is False
    reply = result.structured_content
    assert set(reply) == set(schema["properties"])
    step = reply if single else reply["results"][0]
    assert set(step) == CONFIG_FIELDS
    assert step == {
        **{key: record[key] for key in CONFIG_FIELDS},
        "requirements": {"rules": ["weight"]},
    }
    assert minted not in json.dumps(reply) + result.content[0].text


# spec: CONN-WGER-AGENT-CONNECTOR-CONTENT-R024
def test_every_data_resource_has_an_ontology_class():
    """A resource without a class would make the connector pack unbuildable."""

    async def read():
        server = build_server("wger_agent", command_args=[])[1]
        async with Client(server) as client:
            return await client.read_resource("connector://resources")

    document = json.loads(asyncio.run(read())[0].text)
    unmapped = [
        item["name"] for item in document["descriptors"] if not item["ontology_class"]
    ]
    assert unmapped == []

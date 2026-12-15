"""A nutrition target is a peer of the shared nutrient keys (CONN-WGER-AGENT-CONNECTOR-CONTENT-R005)."""

from __future__ import annotations

from types import SimpleNamespace
from typing import Any

import pytest
from scion_sdk.ingest import AcceptedContract, KnowledgeIngest
from scion_sdk.links import (
    declaration_problem,
    get_contract,
    key_node_id,
    normalize_key,
)

from wger_agent.kg_ingest import (
    CONTRACT,
    GOAL_NUTRIENTS,
    NUTRITION_CONTRACT,
    ingest_nutrition_plans,
)

LINK = get_contract("meal-nutrition-link")
RELATION = "connector:wger-mcp#relations/NutritionTarget/hasLinkKey"


def _node(name: str) -> str:
    return key_node_id(LINK, normalize_key(LINK, name))


class _Transport:
    def __init__(self) -> None:
        self.requests: list[Any] = []

    async def accepted_contract(self, _connector: str) -> AcceptedContract:
        return AcceptedContract(CONTRACT.digest)

    async def source_status(self, connector: str, stream: str) -> Any:
        return SimpleNamespace(
            connector=connector, stream=stream, accepted_checkpoint=None
        )

    async def submit(self, request: Any) -> Any:
        self.requests.append(request)
        return SimpleNamespace(
            affected_count=len(request.records),
            relationship_count=len(request.relationships),
        )


@pytest.mark.spec("CONN-WGER-AGENT-CONNECTOR-CONTENT-R005")
def test_the_target_class_is_a_peer_and_every_goal_is_a_usable_key() -> None:
    assert (
        declaration_problem(NUTRITION_CONTRACT, "peer", "NutritionTarget", "hasLinkKey")
        is None
    )
    assert {normalize_key(LINK, n) for n in GOAL_NUTRIENTS.values()} == {
        f"nutrient:{n}" for n in ("energy", "protein", "carbohydrates", "fat")
    }


@pytest.mark.spec("CONN-WGER-AGENT-CONNECTOR-CONTENT-R005")
async def test_a_plan_with_goals_links_its_target_to_one_key_per_goal() -> None:
    transport = _Transport()
    result = await ingest_nutrition_plans(
        [
            {"id": 1, "goal_energy": 2400, "goal_protein": 180, "goal_fat": None},
            {"id": 2, "goal_protein": 90},
        ],
        ingest=KnowledgeIngest(transport, loop=None),
    )
    assert result["link_refusals"] == 0
    request = transport.requests[0]
    assert {
        r.record_id for r in request.records if r.record_id.startswith("linkkey:")
    } == {
        _node("energy"),
        _node("protein"),
    }
    assert {
        (r.source.record_id, r.target.record_id)
        for r in request.relationships
        if r.relation_reference == RELATION
    } == {
        ("wellness:nutritiontarget:1", _node("energy")),
        ("wellness:nutritiontarget:1", _node("protein")),
        ("wellness:nutritiontarget:2", _node("protein")),
    }


@pytest.mark.spec("CONN-WGER-AGENT-CONNECTOR-CONTENT-R005")
async def test_a_plan_without_goals_has_no_target_and_no_edge() -> None:
    transport = _Transport()
    result = await ingest_nutrition_plans(
        [{"id": 3, "description": "log only"}],
        ingest=KnowledgeIngest(transport, loop=None),
    )
    assert result == {"nodes": 1, "edges": 0, "link_refusals": 0}
    ids = {r.record_id for r in transport.requests[0].records}
    assert ids == {"wellness:nutritionplan:3"}

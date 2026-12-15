"""Medulla ingestion for wger wellness records.

CONCEPT:AU-KG.ingest.enterprise-source-extractor. The wger-agent connector pushes
wger wellness records into the ONE medulla knowledge graph as **typed OWL
nodes** (``:Exercise``, ``:WorkoutRoutine``, ``:WorkoutSession``, ``:NutritionPlan``)
+ links through ``scion_sdk.ingest`` -- the generated ``SourceIngest``
client, not a local ingestion helper. Node ids follow ``wellness:<class>:<externalId>``.
"""

from __future__ import annotations

import hashlib
import logging
from pathlib import Path
from typing import Any

from scion_sdk.ingest import (
    ChangeSet,
    ContractSource,
    Document,
    Entity,
    IngestError,
    KnowledgeIngest,
    Relationship,
    current_ingest,
)
from scion_sdk.links import (
    HAS_LINK_KEY,
    LINK_KEY_NODE_TYPE,
    LinkContractError,
    get_contract,
    key_node_id,
    normalize_key,
)

logger = logging.getLogger("wger_agent.kg")

#: The local declaration the engine must have accepted: the connector's mappings.
_DECLARATION = Path(__file__).parent / "ontology" / "mappings" / "source.yaml"

#: The contract every binding of this connector runs under; its digest is the
#: SHA-256 of the shipped mapping declaration, so a changed declaration is
#: refused (``contract_not_accepted``) until the engine accepts the new one.
CONTRACT = ContractSource(digest=hashlib.sha256(_DECLARATION.read_bytes()).hexdigest())

_BINDING = CONTRACT.bind("wger-mcp", "fitness")

#: The meal-to-nutrient join: a nutrition target is a peer, keyed by each nutrient it sets a goal for.
NUTRITION_CONTRACT = "meal-nutrition-link"
#: The goal fields of a wger nutrition plan and the nutrient each one sets.
GOAL_NUTRIENTS = {
    "goal_energy": "energy",
    "goal_protein": "protein",
    "goal_carbohydrates": "carbohydrates",
    "goal_fat": "fat",
}

_ENTITY_RESERVED_KEYS = frozenset({"id", "node_type"})
_RELATIONSHIP_RESERVED_KEYS = frozenset({"source", "target", "relationship"})


def _to_entity(record: dict[str, Any]) -> Entity:
    return Entity(
        id=record.get("id"),
        node_type=record.get("node_type"),
        properties={
            key: value
            for key, value in record.items()
            if key not in _ENTITY_RESERVED_KEYS
        },
    )


def _to_relationship(record: dict[str, Any]) -> Relationship:
    properties = {
        key: value
        for key, value in record.items()
        if key not in _RELATIONSHIP_RESERVED_KEYS
    }
    return Relationship(
        source=record["source"],
        target=record["target"],
        relationship=record["relationship"],
        properties=properties or None,
    )


async def ingest_entities(
    entities: list[dict[str, Any]],
    relationships: list[dict[str, Any]] | None = None,
    *,
    ingest: KnowledgeIngest | None = None,
) -> dict[str, int]:
    """Write typed OWL nodes (+ edges) into medulla via the SDK ingest facade.

    Uses canonical ``node_type`` / ``relationship`` structural fields and surfaces
    a malformed change set or a refused commit as ``IngestError``.
    """
    if not entities:
        raise IngestError("ingest_entities needs at least one entity")
    change_set = ChangeSet(
        entities=tuple(_to_entity(entity) for entity in entities),
        relationships=tuple(
            _to_relationship(relationship) for relationship in relationships or ()
        ),
    )
    service = ingest or current_ingest()
    receipt = await service.submit(_BINDING, change_set)
    return {"nodes": receipt.affected_count, "edges": receipt.relationship_count}


async def ingest_documents(
    documents: list[dict[str, Any]],
    *,
    ingest: KnowledgeIngest | None = None,
) -> dict[str, int]:
    """Write text records as ``:Document`` nodes (semantic-search fodder).

    Each doc: ``{"id":..., "text":..., "title"?:..., "source_uri"?:..., ...props}``.
    """
    if not documents:
        raise IngestError("ingest_documents needs at least one document")
    change_set = ChangeSet(
        documents=tuple(
            Document(
                id=doc["id"],
                text=doc["text"],
                title=doc.get("title"),
                source_uri=doc.get("source_uri"),
                properties={
                    key: value
                    for key, value in doc.items()
                    if key not in {"id", "text", "title", "source_uri"}
                },
            )
            for doc in documents
        )
    )
    service = ingest or current_ingest()
    receipt = await service.submit(_BINDING, change_set)
    return {"nodes": receipt.affected_count, "edges": receipt.relationship_count}


def _dict_items(items: Any) -> list[dict[str, Any]]:
    """Return only the dict elements of an iterable, dropping anything else."""
    return [item for item in items if isinstance(item, dict)]


def _records(resp: Any) -> list[dict[str, Any]]:
    """Normalise a wger API response (DRF list dict / single dict / list) to a list."""
    if resp is None:
        return []
    if isinstance(resp, list):
        return _dict_items(resp)
    if not isinstance(resp, dict):
        return []
    results = resp.get("results")
    if isinstance(results, list):
        return _dict_items(results)
    return [resp]


async def ingest_exercises(
    exercises: Any,
    *,
    ingest: KnowledgeIngest | None = None,
) -> dict[str, int]:
    """Map wger exercise records -> ``:Exercise`` nodes and ingest."""
    entities: list[dict[str, Any]] = []
    for ex in _records(exercises):
        eid = ex.get("id")
        if eid is None:
            continue
        entities.append(
            {
                "id": f"wellness:exercise:{eid}",
                "node_type": "Exercise",
                "name": ex.get("name"),
                "uuid": ex.get("uuid"),
                "category": ex.get("category"),
                "last_update": ex.get("last_update"),
                "externalToolId": str(eid),
            }
        )
    return await ingest_entities(entities, ingest=ingest)


async def ingest_routines(
    routines: Any,
    *,
    ingest: KnowledgeIngest | None = None,
) -> dict[str, int]:
    """Map wger routine records -> ``:WorkoutRoutine`` nodes and ingest."""
    entities: list[dict[str, Any]] = []
    for rt in _records(routines):
        rid = rt.get("id")
        if rid is None:
            continue
        entities.append(
            {
                "id": f"wellness:routine:{rid}",
                "node_type": "WorkoutRoutine",
                "name": rt.get("name"),
                "description": rt.get("description"),
                "start_date": rt.get("start") or rt.get("start_date"),
                "end_date": rt.get("end") or rt.get("end_date"),
                "externalToolId": str(rid),
            }
        )
    return await ingest_entities(entities, ingest=ingest)


async def ingest_workout_sessions(
    sessions: Any,
    *,
    ingest: KnowledgeIngest | None = None,
) -> dict[str, int]:
    """Map wger workout-session records -> ``:WorkoutSession`` nodes (+ routine link)."""
    entities: list[dict[str, Any]] = []
    relationships: list[dict[str, Any]] = []
    for s in _records(sessions):
        sid = s.get("id")
        if sid is None:
            continue
        node_id = f"wellness:session:{sid}"
        entities.append(
            {
                "id": node_id,
                "node_type": "WorkoutSession",
                "date": s.get("date"),
                "impression": s.get("impression"),
                "notes": s.get("notes"),
                "time_start": s.get("time_start"),
                "time_end": s.get("time_end"),
                "externalToolId": str(sid),
            }
        )
        routine = s.get("routine")
        if routine is not None:
            relationships.append(
                {
                    "source": node_id,
                    "target": f"wellness:routine:{routine}",
                    "relationship": "sessionOfRoutine",
                }
            )
    return await ingest_entities(entities, relationships, ingest=ingest)


def _target_links(
    plan: dict[str, Any], target_id: str, seen_keys: set[str], refused: list[str]
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """The shared nutrient key nodes and ``hasLinkKey`` links of one plan's goals.

    One edge per goal the plan sets a value for. A goal whose nutrient is no
    usable key refuses that one edge (recorded in ``refused``).
    """
    entities: list[dict[str, Any]] = []
    relationships: list[dict[str, Any]] = []
    contract = get_contract(NUTRITION_CONTRACT)
    for field, nutrient in GOAL_NUTRIENTS.items():
        if plan.get(field) is None:
            continue
        try:
            key = normalize_key(contract, nutrient)
        except LinkContractError as exc:
            logger.warning("nutrient link key refused for %s: %s", target_id, exc.code)
            refused.append(f"{target_id}:{field}")
            continue
        key_id = key_node_id(contract, key)
        if key_id not in seen_keys:
            seen_keys.add(key_id)
            entities.append(
                {
                    "id": key_id,
                    "node_type": LINK_KEY_NODE_TYPE,
                    "contract": contract.name,
                    "key": key,
                }
            )
        relationships.append(
            {"source": target_id, "target": key_id, "relationship": HAS_LINK_KEY}
        )
    return entities, relationships


async def ingest_nutrition_plans(
    plans: Any,
    *,
    ingest: KnowledgeIngest | None = None,
) -> dict[str, int]:
    """Map wger nutrition-plan records -> ``:NutritionPlan`` nodes and ingest.

    A plan that sets nutrient goals also yields a ``:NutritionTarget`` node that
    links to the shared nutrient key node of each goal; ``link_refusals`` counts
    the edges refused.
    """
    entities: list[dict[str, Any]] = []
    relationships: list[dict[str, Any]] = []
    seen_keys: set[str] = set()
    refused: list[str] = []
    for p in _records(plans):
        pid = p.get("id")
        if pid is None:
            continue
        entities.append(
            {
                "id": f"wellness:nutritionplan:{pid}",
                "node_type": "NutritionPlan",
                "description": p.get("description"),
                "only_logging": p.get("only_logging"),
                "goalEnergy": p.get("goal_energy"),
                "goalProtein": p.get("goal_protein"),
                "goal_carbohydrates": p.get("goal_carbohydrates"),
                "goal_fat": p.get("goal_fat"),
                "creation_date": p.get("creation_date"),
                "externalToolId": str(pid),
            }
        )
        target_id = f"wellness:nutritiontarget:{pid}"
        key_nodes, key_edges = _target_links(p, target_id, seen_keys, refused)
        if key_edges or key_nodes:
            entities.append(
                {
                    "id": target_id,
                    "node_type": "NutritionTarget",
                    "externalToolId": str(pid),
                }
            )
            entities.extend(key_nodes)
            relationships.extend(key_edges)
    written = await ingest_entities(entities, relationships, ingest=ingest)
    return {**written, "link_refusals": len(refused)}

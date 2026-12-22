# CONN-WGER-AGENT-CONNECTOR-CONTENT — Research

## Grounding

- Goals: `wger_agent/api/api_client_nutrition.py:20` (`create_nutrition_plan`) takes energy, protein, carbohydrate, fat and fibre goals.
- Diary: `wger_agent/api/api_client_nutrition.py:157` writes one entry per ingredient and amount.
- Writes ask first: `wger_agent/tool_effects.py:3` declares every operation that sends a write verb, and an unconfirmed call sends nothing (`CONN-WGER-AGENT-CONNECTOR-CONTENT-R023`).
- Ingest: `wger_agent/kg_ingest.py:326` maps a plan with goals to a `NutritionTarget`.

## Assumptions

- A-1: The service holds a barcode for part of its ingredients. Status: decided D-2. Decision: a line without an exact barcode match returns candidates and is not logged.

## Gap sweep

- crud: n/a: the connector stores no record
- consumers: `CONN-WGER-AGENT-CONNECTOR-CONTENT-R025.6`
- config: n/a: no new setting
- docs: n/a: the tool descriptions and the README table document the tools
- observability: n/a: the SDK records each call without its values
- security-privacy: `CONN-WGER-AGENT-CONNECTOR-CONTENT-R025.1`
- performance: n/a: bounded pages under the SDK limits
- deploy: n/a: a connector release carries it
- non-goals: n/a: the connector gives no medical advice and reads no recipe

## Contradictions

- same-repo: none found
- cross-repo-index: none found
- constitution: none found
- ecosystem-boundaries: none found

## Decisions

- D-1: The connector computes no target and no verdict; the engine rules do.
- D-2: One confirmation covers one call. A confirmation per food line would teach the person to click without reading.
- D-3: A wrong food in a diary is worse than a missing one, so only an exact match logs.
- D-4: Design of `CONN-WGER-AGENT-CONNECTOR-CONTENT-R025`: one module `wger_agent/mcp/nutrition_loop.py`, thin tools over existing client methods, no state.

## Alternatives

- A recipe stored as one custom ingredient. Rejected: it fills the ingredient list with private meals and hides the foods.

## Review

- Author: spec group home
- Reviewer: pending

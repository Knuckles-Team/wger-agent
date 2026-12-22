# CONN-WGER-AGENT-CONNECTOR-CONTENT — The connector serves its packaged content

Owner: wger-agent. Cross-repo IDs: `SCION-CONNECTOR-CONTROL-R071`, `SCION-CONNECTOR-CONTROL-R073`.

## Purpose and user stories

The `wger-mcp` server serves its packaged skills, prompts and ontology to any client, with no wiring of its own.

## Delivery mapping

Component: wger-agent connector
Part: conn.home.wger-agent — wger-agent

Code: ../../wger_agent/__init__.py

## Why a new spec

Searched `specs/` of `wger-agent` with `git grep` for the terms of this spec. No other spec of this repository owns the capability, so this spec owns it.

## User Scenarios & Testing

### User Story 1 - Default content (Priority: P1)

The fleet operator and the engine rely on this behaviour of `wger-agent`: `pyproject.toml` declares `wger-mcp` as the single `scion_sdk.connector` entry point. It is proven independently of the other stories.

**Acceptance Scenarios**:

1. **Given** the `wger-agent` connector built from the default branch, **When** `tests/test_default_content_surfaces.py::test_default_content_surfaces` runs, **Then** `resources/list` includes `skill://` and `ontology://`; `prompts/list` includes each packaged prompt.

### User Story 2 - The pack extends only the core ontology (Priority: P1)

The fleet operator and the engine rely on this behaviour of ``: its pack adds terms under the core ontology and declares no second copy of a core term. It is proven independently of the other stories.

**Acceptance Scenarios**:

1. **Given** the `` connector built from the default branch, **When** `tests/test_ontology_extends_core.py::test_pack_declares_no_core_term` runs, **Then** the served Turtle declares none of the listed core terms.

### User Story 3 - Train, eat and adjust (Priority: P1)

A person sets a goal, logs meals and sees once a week whether the plan works.

**Acceptance Scenarios**:

1. **Given** a weight and a height, **When** the inputs are read, **Then** each value returns with its date (`CONN-WGER-AGENT-CONNECTOR-CONTENT-R025.2`).
2. **Given** a cooked meal, **When** it is logged twice, **Then** the diary holds it once (`CONN-WGER-AGENT-CONNECTOR-CONTENT-R025.4`).
3. **Given** a meal with eight foods, **When** the person confirms once, **Then** all matched foods are logged (`CONN-WGER-AGENT-CONNECTOR-CONTENT-R025.4`).
4. **Given** a meal or a workout without a confirmation and without an approved plan, **When** it is logged, **Then** it refuses and nothing is sent (`CONN-WGER-AGENT-CONNECTOR-CONTENT-R023`).

### Edge Cases

- The vendor service is unreachable or rejects the credential: the connector returns the SDK typed error and never a partial result.
- An argument outside the documented inputs is refused with the SDK typed refusal and causes no effect on the vendor service.
- Two active nutrition plans: the tool asks for the plan id (`CONN-WGER-AGENT-CONNECTOR-CONTENT-R025.3`).

## Requirements

- **FR-001**: Default content. Rows: `CONN-WGER-AGENT-CONNECTOR-CONTENT-R001`.
- **FR-002**: The pack extends only the core ontology. Rows: `CONN-WGER-AGENT-CONNECTOR-CONTENT-R002`.
- **FR-003**: Admin account operations are not served by the upstream; the connector answers a typed refusal and reports its account model so onboarding plans a first-sign-in account. Rows: `CONN-WGER-AGENT-CONNECTOR-CONTENT-R021`, `CONN-WGER-AGENT-CONNECTOR-CONTENT-R022`.
- **FR-004**: Every write asks first, and the verb decides what a write is. Rows: `CONN-WGER-AGENT-CONNECTOR-CONTENT-R023`.
- **FR-005**: The progression reads are closed. Rows: `CONN-WGER-AGENT-CONNECTOR-CONTENT-R024`.
- **FR-006**: The training system gives inputs, keeps the accepted target and logs meals. Rows: `CONN-WGER-AGENT-CONNECTOR-CONTENT-R025`.

## Success Criteria

- **SC-001**: `resources/list` includes `skill://` and `ontology://`; `prompts/list` includes each packaged prompt. Rows: `CONN-WGER-AGENT-CONNECTOR-CONTENT-R001`.
- **SC-002**: The served Turtle declares none of the listed core terms. Rows: `CONN-WGER-AGENT-CONNECTOR-CONTENT-R002`.
- **SC-003**: No unconfirmed write reaches the server or the graph. Rows: `CONN-WGER-AGENT-CONNECTOR-CONTENT-R023`.
- **SC-004**: A progression read returns its known fields only. Rows: `CONN-WGER-AGENT-CONNECTOR-CONTENT-R024`.
- **SC-005**: No log line or trace holds a body value or a nutrient amount. Rows: `CONN-WGER-AGENT-CONNECTOR-CONTENT-R025.1`.

## Assumptions

- The `wger-agent` package keeps the entry point and module layout named in the rows.
- The shared SDK supplies the transport, authentication, retry and certification helpers the rows reuse.

## Overlap check

- `mealie-mcp` serves recipes and meal plans. It has no exercises, routines, workout logs or body measurements.
- `world-reference-mcp` serves nutrient reference data for foods, not a person's plan or log.
- Neither can carry a training log, so this connector stays separate and joins them through the shared nutrient key.

## Cross-connector use cases

The nutrition target classes join with the classes other fleet connectors serve through the shared key of the `meal-nutrition-link` contract.

### CQ-1 Which recipes supply the nutrients a person's target requires?

- Join keys: mealie-mcp serves Recipe nutrition, wger-agent serves NutritionTarget, world-reference-mcp serves nutrient reference data
- OWL: Ingredient hasLinkKey LinkKey; NutritionTarget hasLinkKey LinkKey; core:requiresNutrient is derived over the shared key node
- SHACL: every nutrient key matches nutrient:<lower-case-hyphenated name>
- UQL: SELECT ?r ?g WHERE { ?r core:requiresNutrient ?n . ?g core:requiresNutrient ?n }

### CQ-2 Which meal plan entries cover a daily nutrient summary?

- Join keys: mealie-mcp serves MealPlan, wger-agent serves MealEntry and DailyNutrientSummary, world-reference-mcp serves nutrient reference data
- OWL: MealPlan hasLinkKey LinkKey; DailyNutrientSummary hasLinkKey LinkKey
- SHACL: two peers of one nutrient reach the same linkkey node id
- UQL: SELECT ?p ?s WHERE { ?p core:hasLinkKey ?k . ?s core:hasLinkKey ?k . FILTER(?p != ?s) }

### CQ-3 Which nutrients does a recipe carry that no target tracks?

- Join keys: mealie-mcp serves Ingredient, wger-agent serves NutritionTarget, world-reference-mcp serves nutrient reference data
- OWL: Ingredient hasLinkKey LinkKey; NutritionTarget hasLinkKey LinkKey
- SHACL: a nutrient key names at most one key node
- UQL: SELECT ?k WHERE { ?i core:hasLinkKey ?k . FILTER NOT EXISTS { ?g a core:Goal ; core:hasLinkKey ?k } }

## Traceability

| Label | Rows | Design section | Test ID | Evidence |
|---|---|---|---|---|
| FR-001 | `CONN-WGER-AGENT-CONNECTOR-CONTENT-R001` | plan.md Production caller chain | T-001 | tests/test_default_content_surfaces.py::test_default_content_surfaces |
| FR-002 | `CONN-WGER-AGENT-CONNECTOR-CONTENT-R002` | plan.md Production caller chain | T-002 | tests/test_ontology_extends_core.py::test_pack_declares_no_core_term |
| FR-003 | `CONN-WGER-AGENT-CONNECTOR-CONTENT-R021`, `CONN-WGER-AGENT-CONNECTOR-CONTENT-R022` | [plan.md](plan.md) | `tests/test_account_model.py::test_admin_account_actions_refuse_not_supported_upstream_without_a_request` | [test-spec.md](test-spec.md) |
| FR-004 | `CONN-WGER-AGENT-CONNECTOR-CONTENT-R023` | [plan.md](plan.md) | `tests/test_tool_effects.py::test_every_served_tool_has_its_declared_effect` | [test-spec.md](test-spec.md) |
| FR-005 | `CONN-WGER-AGENT-CONNECTOR-CONTENT-R024` | [plan.md](plan.md) | `tests/test_tool_effects.py::test_a_config_read_serves_only_its_known_fields` | [test-spec.md](test-spec.md) |

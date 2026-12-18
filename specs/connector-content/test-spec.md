# CONN-WGER-AGENT-CONNECTOR-CONTENT — Test specification

Governing spec: [spec.md](spec.md).

| Test ID | Requirement | Proving test | Expected observation |
|---|---|---|---|
| T-001 | `CONN-WGER-AGENT-CONNECTOR-CONTENT-R001` | `tests/test_default_content_surfaces.py::test_default_content_surfaces` | `resources/list` includes `skill://` and `ontology://`; `prompts/list` includes each packaged prompt. |
| T-002 | `CONN-WGER-AGENT-CONNECTOR-CONTENT-R002` | `tests/test_ontology_extends_core.py::test_pack_declares_no_core_term` | The served Turtle declares none of the listed core terms. |

## Negative and boundary cases

Each proving test above includes the refusal or error case that its row names. A vendor outage or an unauthorised call must return the SDK typed error.

## Quality and release proof

Run `uv run pytest tests` and `pre-commit run --all-files` from the repository root. A planned test is added by the code change that lands the row.

## Row test entries

- `CONN-WGER-AGENT-CONNECTOR-CONTENT-R003`: `tests/test_scion_0_17.py::test_the_scion_sdk_0_17_line_is_served` — parses pyproject.toml, asserts every scion-sdk requirement holds >=0.17.1,<0.18, reads uv.lock for a resolved 0.17.x scion-sdk, and imports the SDK RefusalError the served refusals ride on.
- `CONN-WGER-AGENT-CONNECTOR-CONTENT-R004`: `tests/test_surface_aggregator.py::test_the_served_surface_is_byte_identical` (planned): the served surface reads byte-identical through the declaration module alone and through the aggregator's reachable modules.
- `CONN-WGER-AGENT-CONNECTOR-CONTENT-R005`: `tests/test_link_emission.py::test_the_target_class_is_a_peer_and_every_goal_is_a_usable_key`, `tests/test_link_emission.py::test_a_plan_with_goals_links_its_target_to_one_key_per_goal`, `tests/test_link_emission.py::test_a_plan_without_goals_has_no_target_and_no_edge` (the emitted record carries the edge with the contract and role, the key normalizes through the contract, and a record with an unusable key yields a counted per-edge refusal that does not fail the run), `tests/test_served_declaration.py::test_the_served_declaration_carries_the_declared_edges`
- `CONN-WGER-AGENT-CONNECTOR-CONTENT-R021`: `tests/test_account_model.py::test_admin_account_actions_refuse_not_supported_upstream_without_a_request` (planned): each of the three actions refuses `NOT_SUPPORTED_UPSTREAM` with its `alternative` and the recorded transport sees no request.
- `CONN-WGER-AGENT-CONNECTOR-CONTENT-R022`: `tests/test_account_model.py::test_describe_account_model_is_closed_and_holds_no_user_data` (planned): the record has exactly the five fields, the three capability flags are false, and a failing profile read gives `own_profile_readable` false instead of an error.

## Failure modes

| Row | Invalid input | Missing dependency | Concurrency or race | Partial failure | Retry and idempotency | Timeout or limit | Authz boundary | Upgrade, migration, rollback |
|---|---|---|---|---|---|---|---|---|
| `CONN-WGER-AGENT-CONNECTOR-CONTENT-R003` | n/a: the row reads a manifest and a lock, it takes no input | n/a: the dependency set is fixed by pyproject.toml | n/a: resolution is single-threaded at build time | n/a: the manifest and the lock resolve whole or not at all | n/a: reading them is a pure read | n/a: no I/O beyond the local files | n/a: the row holds no credential | `CONN-WGER-AGENT-CONNECTOR-CONTENT-R003` (the bound test fails when a pin leaves the 0.17 line or the lock resolves another line) |
| `CONN-WGER-AGENT-CONNECTOR-CONTENT-R004` | `CONN-WGER-AGENT-CONNECTOR-CONTENT-R004` (a malformed aggregator re-export refuses at the reader, naming the module and the line). | `CONN-WGER-AGENT-CONNECTOR-CONTENT-R004` (the reader follows the aggregator's in-package imports; without the reachable modules it reads nothing rather than a partial surface). | n/a: the audit reads the package offline and holds no shared state. | n/a: the audit reads every reachable module in one run and reports all gaps at once. | n/a: the read is deterministic over the package content. | n/a: the read sets no limit and walks the package only. | n/a: the audit reads the package and holds no credentials. | n/a: the re-export is a module shape inside the package; a rollback restores the single-module declaration file. |
| `CONN-WGER-AGENT-CONNECTOR-CONTENT-R005` | `CONN-WGER-AGENT-CONNECTOR-CONTENT-R005` (a value that is no usable key refuses that one edge with LINK_KEY_INVALID; the run completes) | n/a: the key function ships in the pinned scion-sdk | n/a: the key is a pure function of the record's field | `CONN-WGER-AGENT-CONNECTOR-CONTENT-R005` (a refused key leaves the record and its other edges in the batch) | `CONN-WGER-AGENT-CONNECTOR-CONTENT-R005` (the key node id is a function of the contract and the normalized key, so a replay mints the same node) | n/a: the key is computed in process, no I/O | n/a: the edge reads a field of the record the read already returned | `CONN-WGER-AGENT-CONNECTOR-CONTENT-R005` (the floor moves to scion-sdk 0.17, which carries the contract) |
| `CONN-WGER-AGENT-CONNECTOR-CONTENT-R021` | `CONN-WGER-AGENT-CONNECTOR-CONTENT-R021` (an unknown action keeps the existing action refusal) | n/a: the row sends no request | n/a: the row holds no state | n/a: the row sends no request | `CONN-WGER-AGENT-CONNECTOR-CONTENT-R021` (every repeat answers the same refusal) | n/a: no I/O | `CONN-WGER-AGENT-CONNECTOR-CONTENT-R021` (the refusal is the same for every caller, so no caller learns whether an account exists) | `CONN-WGER-AGENT-CONNECTOR-CONTENT-R021` (when the upstream gains an admin API the refusal is replaced by a row that serves the action) |
| `CONN-WGER-AGENT-CONNECTOR-CONTENT-R022` | n/a: the action takes no input | `CONN-WGER-AGENT-CONNECTOR-CONTENT-R022` (an unreachable server gives `own_profile_readable` false, not an error) | n/a: a pure read | n/a: one optional read | n/a: a read repeats safely | `CONN-WGER-AGENT-CONNECTOR-CONTENT-R022` (the profile read has the connector timeout) | `CONN-WGER-AGENT-CONNECTOR-CONTENT-R022` (the profile read uses the caller's own token only) | n/a: additive read action |

# Wger

[Pages](https://knuckles-team.github.io/wger-agent/) | [Canopy](https://knuckles-team.github.io/architecture/#repo=wger-agent) | [Organization](https://knuckles-team.github.io/)

[![PyPI](https://img.shields.io/pypi/v/wger-agent)](https://pypi.org/project/wger-agent/) [![License](https://img.shields.io/pypi/l/wger-agent)](LICENSE) [![CI](https://github.com/Knuckles-Team/wger-agent/actions/workflows/connector.yml/badge.svg)](https://github.com/Knuckles-Team/wger-agent/actions/workflows/connector.yml)

Plan workouts and meals and track your training, body weight and measurements in a wger workout manager, with the public exercise and ingredient catalogue to build from.

## What you can ask

- Find exercises that train the biceps with dumbbells.
- Create a three-day routine called Push Pull Legs and log today's bench press as 3 sets of 8 at 60 kg.
- What did I eat this week according to my nutrition diary, and how has my weight changed this month?

## Use it through Arbora

```bash
arbora plugin install --harness <harness>
```

`<harness>` is one of `claude-code`, `opencode`, `codex`, `grok`. Then ask your harness to find the tools: `find(intent="Wger tools")`. Arbora serves this connector as the fleet server `wger-agent`.

If `find` does not list the tools, the connector is not enabled in your Arbora yet. Ask the operator of your Arbora to enable `wger-agent`, or start it yourself as below.

Without Arbora, install the package and start the server yourself:

```bash
pip install wger-agent
WGER_TOKEN=your-api-token wger-agent --transport stdio
```

## Example

Returns exercises whose name matches squat; nothing is changed.

```python
act(
    op="fleet.call",
    params={
        "server": "wger-agent",
        "tool": "wger_search_exercises",
        "arguments": {"term": "squat"},
    },
)
```

## Tools by purpose

136 tools; 74 only read and change nothing. The last column names every tool that changes or removes data.

| Purpose | What you can do | Tools that change or remove data |
|---|---|---|
| Exercise catalogue | Search and read exercises with their images, videos, translations, categories, muscles, equipment and variations. | none |
| Routines | Build routines from days, slots and exercise entries with their sets, repetitions, weight, rest and effort settings, and browse workout templates. | `wger_create_day`, `wger_create_max_repetitions_config`, `wger_create_max_rest_config`, `wger_create_max_rir_config`, `wger_create_max_sets_config`, `wger_create_max_weight_config`, `wger_create_repetitions_config`, `wger_create_rest_config`, `wger_create_rir_config`, `wger_create_routine`, `wger_create_sets_config`, `wger_create_slot`, `wger_create_slot_entry`, `wger_create_weight_config`, `wger_delete_day`, `wger_delete_repetitions_config`, `wger_delete_rest_config`, `wger_delete_rir_config`, `wger_delete_routine`, `wger_delete_sets_config`, `wger_delete_slot`, `wger_delete_slot_entry`, `wger_delete_weight_config`, `wger_update_day`, `wger_update_repetitions_config`, `wger_update_rest_config`, `wger_update_rir_config`, `wger_update_routine`, `wger_update_sets_config`, `wger_update_slot`, `wger_update_slot_entry`, `wger_update_weight_config` |
| Workout logs | Record, read, update and delete workout sessions and the sets you logged in them. | `wger_create_workout_log`, `wger_create_workout_session`, `wger_delete_workout_log`, `wger_delete_workout_session`, `wger_update_workout_log`, `wger_update_workout_session` |
| Nutrition | Manage nutrition plans, meals and meal items, keep a food diary, and look up ingredients. | `wger_create_meal`, `wger_create_meal_item`, `wger_create_nutrition_diary_entry`, `wger_create_nutrition_plan`, `wger_delete_meal`, `wger_delete_meal_item`, `wger_delete_nutrition_diary_entry`, `wger_delete_nutrition_plan`, `wger_update_meal`, `wger_update_meal_item`, `wger_update_nutrition_plan` |
| Body weight and measurements | Log and read body weight, custom measurements and their categories, and view the progress gallery. | `wger_create_measurement`, `wger_create_measurement_category`, `wger_create_weight_entry`, `wger_delete_measurement`, `wger_delete_measurement_category`, `wger_delete_weight_entry`, `wger_update_measurement`, `wger_update_weight_entry` |
| Profile and trophies | Read and update your profile, see your statistics and the trophies you have earned. | `wger_update_user_profile` |
| Reference data | Read languages, licences, units and the log of deleted records. | none |
| Knowledge graph | Load exercises, routines, workout sessions and nutrition plans into the knowledge graph. | `wger_ingest_exercises`, `wger_ingest_nutrition_plans`, `wger_ingest_routines`, `wger_ingest_workout_sessions` |

## Settings

| Setting | Required | What it does |
|---|---|---|
| `WGER_URL` | no | Address of your wger server; defaults to the public wger.de. |
| `WGER_TOKEN` | yes | Your wger API token, found in your account settings. |

Transport, port, TLS profile and telemetry settings that every connector shares come from the SDK (`SCION_*` and `MCP_*`; see the scion-sdk documentation). Secrets are never written to logs.

## Development

```bash
scripts/bootstrap.sh
uv run pytest
```

Architecture and the full environment-variable reference are in [`docs/`](docs/).

## License

MIT. See [LICENSE](LICENSE).

"""What Wger provides to the core (SCION-CONNECTOR-CONTROL-R075.9).

Declared in typed code; the served ``connector://resources`` is derived from it.
"""

from __future__ import annotations

from scion_sdk.manifest.connector_declaration import (
    ConnectorDeclaration,
    DashboardCard,
)
from scion_sdk.manifest.connector_profile import (
    ConnectorProfile,
    ProfileExample,
    ProfilePurpose,
    ProfileSetting,
)

PROFILE = ConnectorProfile(
    sentence=(
        "Plan workouts and meals and track your training, body weight and measurements in a wger "
        "workout manager, with the public exercise and ingredient catalogue to build from."
    ),
    asks=(
        "Find exercises that train the biceps with dumbbells.",
        "Create a three-day routine called Push Pull Legs and log today's bench press as 3 sets of 8 at 60 kg.",
        "What did I eat this week according to my nutrition diary, and how has my weight changed this month?",
    ),
    example=ProfileExample(
        tool="wger_search_exercises",
        arguments={"term": "squat"},
        text="Returns exercises whose name matches squat; nothing is changed.",
    ),
    purposes=(
        ProfilePurpose(
            purpose="Exercise catalogue",
            can_do="Search and read exercises with their images, videos, translations, categories, muscles, equipment and variations.",
            tools=(
                "wger_search_exercises",
                "wger_get_exercise*",
                "wger_get_equipment*",
                "wger_get_muscle*",
                "wger_get_variations",
            ),
        ),
        ProfilePurpose(
            purpose="Routines",
            can_do="Build routines from days, slots and exercise entries with their sets, repetitions, weight, rest and effort settings, and browse workout templates.",
            tools=(
                "wger_*_routine",
                "wger_get_routines",
                "wger_*_day",
                "wger_*_days",
                "wger_*_slot",
                "wger_*_slots",
                "wger_*_slot_entr*",
                "wger_*_config",
                "wger_*_configs",
                "wger_get_template",
                "wger_get_templates",
                "wger_get_public_templates",
            ),
        ),
        ProfilePurpose(
            purpose="Workout logs",
            can_do="Record, read, update and delete workout sessions and the sets you logged in them.",
            tools=(
                "wger_create_workout_*",
                "wger_get_workout_*",
                "wger_update_workout_*",
                "wger_delete_workout_*",
            ),
        ),
        ProfilePurpose(
            purpose="Nutrition",
            can_do="Manage nutrition plans, meals and meal items, keep a food diary, and look up ingredients.",
            tools=(
                "wger_create_nutrition_*",
                "wger_get_nutrition_*",
                "wger_update_nutrition_*",
                "wger_delete_nutrition_*",
                "wger_*_meal",
                "wger_*_meals",
                "wger_*_meal_item*",
                "wger_get_ingredient*",
            ),
        ),
        ProfilePurpose(
            purpose="Body weight and measurements",
            can_do="Log and read body weight, custom measurements and their categories, and view the progress gallery.",
            tools=("wger_*_measurement*", "wger_*_weight_entr*", "wger_get_gallery"),
        ),
        ProfilePurpose(
            purpose="Profile and trophies",
            can_do="Read and update your profile, see your statistics and the trophies you have earned.",
            tools=(
                "wger_get_user_profile",
                "wger_update_user_profile",
                "wger_get_user_statistics",
                "wger_get_trophies",
                "wger_get_user_trophies",
            ),
        ),
        ProfilePurpose(
            purpose="Reference data",
            can_do="Read languages, licences, units and the log of deleted records.",
            tools=(
                "wger_get_languages",
                "wger_get_licenses",
                "wger_get_repetition_units",
                "wger_get_weight_units",
                "wger_get_weight_unit_settings",
                "wger_get_deletion_log",
            ),
        ),
        ProfilePurpose(
            purpose="Knowledge graph",
            can_do="Load exercises, routines, workout sessions and nutrition plans into the knowledge graph.",
            tools=("wger_ingest_*",),
        ),
    ),
    settings=(
        ProfileSetting(
            name="WGER_URL",
            required=False,
            meaning="Address of your wger server; defaults to the public wger.de.",
            example="https://wger.example.com",
        ),
        ProfileSetting(
            name="WGER_TOKEN",
            required=True,
            meaning="Your wger API token, found in your account settings.",
            example="your-api-token",
        ),
    ),
)

DECLARATION = ConnectorDeclaration.provides_nothing(
    title="Wger",
    dashboard=DashboardCard(
        widget_type="wger",
        name="Wger",
        category="Lifestyle",
        icon="dumbbell",
        env_prefix="WGER",
    ),
    profile=PROFILE,
)

"""What Wger provides to the core (SCION-CONNECTOR-CONTROL-R075.9).

Declared in typed code; the served ``connector://resources`` is derived from it.
"""

from __future__ import annotations

from scion_sdk.manifest.connector_declaration import (
    ConnectorDeclaration,
    DashboardCard,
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
)

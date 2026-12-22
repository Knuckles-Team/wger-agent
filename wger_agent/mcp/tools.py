# wger_agent/mcp/tools.py
"""Wire-First native knowledge-graph ingestion tools for wger records.

CONCEPT:AU-KG.ingest.enterprise-source-extractor. The API operations are derived by
the SDK, one typed tool per client method. This module holds the connector's own
tools: the ingestion tools, each listing one wger modality through the real client
and pushing it into the medulla knowledge graph as typed OWL nodes (best-effort:
``ingested`` is ``None`` when no KG engine is reachable), and the ``wger_user``
account tool whose actions the SDK serves one tool per action.
"""

from collections.abc import Callable
from typing import Any

from fastmcp import Context, FastMCP
from fastmcp.dependencies import Depends
from mcp.types import ToolAnnotations
from pydantic import Field
from scion_sdk.exceptions import RefusalError
from scion_sdk.mcp.action_dispatch import resolve_action
from scion_sdk.mcp.destructive import (
    destructive_actions,
    destructive_operation,
    guard_destructive,
)

from wger_agent.auth import get_client
from wger_agent.response_models import AccountModel

#: The ingest tools read wger and write to the knowledge graph.
_GRAPH_WRITE = ToolAnnotations(
    read_only_hint=False, destructive_hint=True, idempotent_hint=True
)


def _list_filters(
    limit: int | None, offset: int | None, ordering: str | None
) -> dict[str, Any]:
    values = {"limit": limit, "offset": offset, "ordering": ordering}
    return {key: value for key, value in values.items() if value is not None}


def register_ingest_tools(mcp: FastMCP):
    """CONCEPT:AU-KG.ingest.enterprise-source-extractor: Register the ingestion tools."""

    # Row: CONN-WGER-AGENT-CONNECTOR-CONTENT-R023
    @mcp.tool(tags={"Ingest"}, annotations=_GRAPH_WRITE)
    @destructive_operation
    async def wger_ingest_exercises(
        limit: int | None = Field(default=None, description="Maximum records to list."),
        offset: int | None = Field(default=None, description="Records to skip."),
        ordering: str | None = Field(default=None, description="Ordering field."),
        confirm: bool = Field(
            default=False,
            description="Confirm the graph write when the client cannot be asked.",
        ),
        client=Depends(get_client),
        ctx: Context | None = Field(
            default=None, description="MCP context for progress reporting"
        ),
    ) -> Any:
        """List wger exercises and ingest them into the knowledge graph as :Exercise nodes."""
        refused = await guard_destructive(
            ctx,
            "wger_ingest_exercises",
            {"limit": limit, "offset": offset},
            confirm=confirm is True,
        )
        if refused is not None:
            return refused
        if ctx:
            await ctx.info("Ingesting wger exercises into the knowledge graph...")
        from wger_agent import kg_ingest

        resp = client.get_exercises(**_list_filters(limit, offset, ordering))
        result = await kg_ingest.ingest_exercises(resp)
        return {"listed": len(kg_ingest._records(resp)), "ingested": result}

    # Row: CONN-WGER-AGENT-CONNECTOR-CONTENT-R023
    @mcp.tool(tags={"Ingest"}, annotations=_GRAPH_WRITE)
    @destructive_operation
    async def wger_ingest_routines(
        limit: int | None = Field(default=None, description="Maximum records to list."),
        offset: int | None = Field(default=None, description="Records to skip."),
        ordering: str | None = Field(default=None, description="Ordering field."),
        confirm: bool = Field(
            default=False,
            description="Confirm the graph write when the client cannot be asked.",
        ),
        client=Depends(get_client),
        ctx: Context | None = Field(
            default=None, description="MCP context for progress reporting"
        ),
    ) -> Any:
        """List wger routines and ingest them into the knowledge graph as :WorkoutRoutine nodes."""
        refused = await guard_destructive(
            ctx,
            "wger_ingest_routines",
            {"limit": limit, "offset": offset},
            confirm=confirm is True,
        )
        if refused is not None:
            return refused
        if ctx:
            await ctx.info("Ingesting wger routines into the knowledge graph...")
        from wger_agent import kg_ingest

        resp = client.get_routines(**_list_filters(limit, offset, ordering))
        result = await kg_ingest.ingest_routines(resp)
        return {"listed": len(kg_ingest._records(resp)), "ingested": result}

    # Row: CONN-WGER-AGENT-CONNECTOR-CONTENT-R023
    @mcp.tool(tags={"Ingest"}, annotations=_GRAPH_WRITE)
    @destructive_operation
    async def wger_ingest_workout_sessions(
        limit: int | None = Field(default=None, description="Maximum records to list."),
        offset: int | None = Field(default=None, description="Records to skip."),
        ordering: str | None = Field(default=None, description="Ordering field."),
        confirm: bool = Field(
            default=False,
            description="Confirm the graph write when the client cannot be asked.",
        ),
        client=Depends(get_client),
        ctx: Context | None = Field(
            default=None, description="MCP context for progress reporting"
        ),
    ) -> Any:
        """List wger workout sessions and ingest them into the knowledge graph as :WorkoutSession nodes."""
        refused = await guard_destructive(
            ctx,
            "wger_ingest_workout_sessions",
            {"limit": limit, "offset": offset},
            confirm=confirm is True,
        )
        if refused is not None:
            return refused
        if ctx:
            await ctx.info(
                "Ingesting wger workout sessions into the knowledge graph..."
            )
        from wger_agent import kg_ingest

        resp = client.get_workout_sessions(**_list_filters(limit, offset, ordering))
        result = await kg_ingest.ingest_workout_sessions(resp)
        return {"listed": len(kg_ingest._records(resp)), "ingested": result}

    # Row: CONN-WGER-AGENT-CONNECTOR-CONTENT-R023
    @mcp.tool(tags={"Ingest"}, annotations=_GRAPH_WRITE)
    @destructive_operation
    async def wger_ingest_nutrition_plans(
        limit: int | None = Field(default=None, description="Maximum records to list."),
        offset: int | None = Field(default=None, description="Records to skip."),
        confirm: bool = Field(
            default=False,
            description="Confirm the graph write when the client cannot be asked.",
        ),
        client=Depends(get_client),
        ctx: Context | None = Field(
            default=None, description="MCP context for progress reporting"
        ),
    ) -> Any:
        """List wger nutrition plans and ingest them into the knowledge graph as :NutritionPlan nodes."""
        refused = await guard_destructive(
            ctx,
            "wger_ingest_nutrition_plans",
            {"limit": limit, "offset": offset},
            confirm=confirm is True,
        )
        if refused is not None:
            return refused
        if ctx:
            await ctx.info("Ingesting wger nutrition plans into the knowledge graph...")
        from wger_agent import kg_ingest

        resp = client.get_nutrition_plans(**_list_filters(limit, offset, None))
        result = await kg_ingest.ingest_nutrition_plans(resp)
        return {"listed": len(kg_ingest._records(resp)), "ingested": result}


def find_user(client: Any) -> Any:
    """Refuse the lookup of another person's account before any request.

    The upstream serves the token owner's profile only and has no operation
    to look up another person's account. The refusal holds no credential and
    is the same for every caller; the closed alternative ``first_sign_in``
    names the way an orchestrator plans around it.
    """
    raise RefusalError(
        "NOT_SUPPORTED_UPSTREAM",
        "the upstream serves the token owner's profile only; it has no "
        "operation to look up another person's account; "
        "alternative: first_sign_in",
    )


def ensure_user(client: Any) -> Any:
    """Refuse creating another person's account before any request.

    The upstream serves the token owner's profile only and has no operation
    to create another person's account. The refusal holds no credential and
    is the same for every caller; the closed alternative ``first_sign_in``
    names the way an orchestrator plans around it.
    """
    raise RefusalError(
        "NOT_SUPPORTED_UPSTREAM",
        "the upstream serves the token owner's profile only; it has no "
        "operation to create another person's account; "
        "alternative: first_sign_in",
    )


def set_user_state(client: Any) -> Any:
    """Refuse changing another person's account state before any request.

    The upstream serves the token owner's profile only and has no operation
    to change another person's account state. The refusal holds no credential
    and is the same for every caller; the closed alternative ``identity_group``
    names the way an orchestrator plans around it.
    """
    raise RefusalError(
        "NOT_SUPPORTED_UPSTREAM",
        "the upstream serves the token owner's profile only; it has no "
        "operation to change another person's account state; "
        "alternative: identity_group",
    )


def _profile_readable(client: Any) -> bool:
    """True when the caller's own token reads its profile."""
    try:
        client.get_user_profile()
    except Exception:
        return False
    return True


def describe_account_model(client: Any) -> AccountModel:
    """Return the closed account-model record of the wger user system.

    The record is constant: the upstream can look up, create and disable no
    other account, and an account appears at the person's first sign-in. The
    one read is the caller's own profile: ``own_profile_readable`` is true
    only when the caller's own token reads its profile, and a failing read
    answers false instead of an error. The record holds no user list, token
    or e-mail.
    """
    return AccountModel(own_profile_readable=_profile_readable(client))


_USER_ACTIONS: dict[str, Callable[[Any], Any]] = {
    "find_user": find_user,
    "ensure_user": ensure_user,
    "set_user_state": set_user_state,
    "describe_account_model": describe_account_model,
}


def register_user_tools(mcp: FastMCP):
    """Register the condensed account tool of the wger user system."""

    @mcp.tool(tags={"User"})
    # Row: CONN-WGER-AGENT-CONNECTOR-CONTENT-R021 — ensure_user and
    # set_user_state are the write actions of this tool. The declaration is
    # the owner-approval gate until scion-sdk 0.18.1 replaces
    # destructive_operation/destructive_actions with approval_required, and
    # the served confirm argument is only the second approval layer.
    @destructive_actions("ensure_user", "set_user_state")
    async def wger_user(
        action: str = Field(
            description=(
                "One of: find_user, ensure_user, set_user_state, "
                "describe_account_model. The three admin account actions "
                "answer the typed refusal NOT_SUPPORTED_UPSTREAM with the "
                "closed alternative first_sign_in for create and "
                "identity_group for disable. describe_account_model returns "
                "the closed account-model record."
            )
        ),
        client=Depends(get_client),
        confirm: bool = Field(
            default=False,
            description=(
                "Explicit confirmation of a destructive action, for clients "
                "that cannot be asked to approve it. Only the second approval "
                "layer: the declaration on this tool is the owner-approval "
                "gate."
            ),
        ),
        ctx: Context | None = Field(
            default=None,
            description="MCP context for the owner-approval round trip.",
        ),
    ) -> Any:
        """Serve the account operations of the wger user system.

        The upstream serves a user's own profile only. find_user, ensure_user
        and set_user_state answer the typed refusal NOT_SUPPORTED_UPSTREAM
        before any request, with the closed alternative first_sign_in for
        create and identity_group for disable, so an orchestrator plans around
        the refusal instead of concluding that the tool is missing.
        ensure_user and set_user_state are declared destructive: the SDK asks
        the owner to approve them first, and confirm=true is only the second
        approval layer.
        describe_account_model returns the closed account-model record: the
        three capability flags are false, provisioning is first_sign_in, and
        own_profile_readable is true only when the caller's own token reads
        its profile.
        """
        canonical = resolve_action(action, list(_USER_ACTIONS), service="wger_user")
        if isinstance(canonical, dict):
            return canonical
        return _USER_ACTIONS[canonical](client)

"""The declared effect of every client operation, from the verb it sends.

Row: CONN-WGER-AGENT-CONNECTOR-CONTENT-R023

:func:`declare_operations` runs when the client class is composed, before any
tool is registered. It reads which transport helper each public method calls,
records that verb on the method, and declares every method that sends a write
verb with the SDK ``destructive_operation``. The SDK then serves the write with
its confirmation. Names play no part, and a method that sends nothing is an
error, so a new operation cannot be served without an effect.
"""

from __future__ import annotations

import inspect
import typing
from typing import Any

from pydantic import BaseModel
from scion_sdk.mcp.destructive import destructive_operation
from scion_sdk.mcp.tool_surface import registered_tools

#: The transport helper of the base client and the verb it sends.
WRITE_HELPERS = {
    "_post": "POST",
    "_put": "PUT",
    "_patch": "PATCH",
    "_delete": "DELETE",
}
READ_HELPERS = frozenset({"_get", "_list"})


def declare_operations(client: type, *, base: type) -> None:
    """Record the verb of each public ``client`` method and declare the writes."""
    for name, method in inspect.getmembers(client, inspect.isfunction):
        if name.startswith("_") or hasattr(base, name):
            continue
        calls = set(method.__code__.co_names)
        writes = [verb for helper, verb in WRITE_HELPERS.items() if helper in calls]
        if len(writes) > 1 or not (writes or calls & READ_HELPERS):
            raise TypeError(f"{name}: cannot tell which HTTP verb it sends")
        method.__http_method__ = writes[0] if writes else "GET"
        if writes:
            destructive_operation(method)


#: Field names from which the SDK recognises a record.
_RECORD_KEYS = frozenset({"id", "key", "name", "number", "slug", "uuid"})


def tool_only_schema(schema: dict[str, Any]) -> dict[str, Any]:
    """The same schema, not offered to the graph as a data resource.

    The SDK turns every read whose schema describes keyed records into a data
    resource, and refuses the connector pack when no ontology class matches.
    A closed reply is for the caller; publishing its records to the graph is a
    separate decision. ``allOf`` with one member means the same to a client and
    keeps the read out of that derivation.
    """
    properties = {
        name: {"allOf": [value]}
        if value.get("type") == "array" or name in _RECORD_KEYS or name.endswith("_id")
        else value
        for name, value in schema["properties"].items()
    }
    return {**schema, "properties": properties}


def declare_split_actions(server: Any) -> None:
    """Carry an action tool's declaration to the function served per action.

    The SDK serves the destructive hint of a declared action; the declaration
    itself stays on the undivided tool, where a gate cannot read it.
    """
    for tool in registered_tools(server).values():
        if tool.annotations and tool.annotations.destructive_hint:
            destructive_operation(tool.fn)


def serve_closed_models(server: Any, client: type, *, prefix: str) -> None:
    """Serve the schema of each operation whose return hint is a named model.

    The SDK derives an output schema from plain JSON hints only.
    """
    served = registered_tools(server)
    for name, method in inspect.getmembers(client, inspect.isfunction):
        tool = served.get(f"{prefix}_{name}")
        if tool is None:
            continue
        model = typing.get_type_hints(method).get("return")
        if inspect.isclass(model) and issubclass(model, BaseModel):
            tool.output_schema = tool_only_schema(
                model.model_json_schema(mode="serialization")
            )

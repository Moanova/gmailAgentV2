"""Strict JSON schemas of the managed agents' structured output.

The payload schema of an agent is derived from its Pydantic synthesis model (minus the
`meta`/`agent` envelope fields), with `enum`s injected dynamically from the label
registry's logical keys — never a physical Gmail label name.
"""

import copy
from typing import Any, Iterable

from pydantic import BaseModel

from contracts.models import (
    AGENT_CLASSIFICATION,
    AGENT_SPAM,
    SyntheseClassification,
    SyntheseSpam,
)

_MODELES_PAR_AGENT: dict[str, type[BaseModel]] = {
    AGENT_SPAM: SyntheseSpam,
    AGENT_CLASSIFICATION: SyntheseClassification,
}

_ENUM_URGENCES: list[str] = ["haute", "moyenne", "basse"]
_PREFIXE_CLASSIFICATION = "classification."


class AgentInconnuError(ValueError):
    """Unknown agent (outside spam / classification)."""


def _schema_payload(cls: type[BaseModel], *, exclure: tuple[str, ...] = ("meta", "agent")) -> dict[str, Any]:
    """JSON schema of an agent's output payload: the model's Pydantic schema minus the excluded
    fields (`meta`, `agent`) and unreferenced definitions."""
    schema = copy.deepcopy(cls.model_json_schema())
    schema["additionalProperties"] = False
    for champ in exclure:
        schema.get("properties", {}).pop(champ, None)
        if champ in schema.get("required", []):
            schema["required"].remove(champ)
    defs: dict[str, Any] = schema.get("$defs", {})
    if not defs:
        return schema
    utilises: set[str] = set()

    def collecter_refs(node: Any) -> None:
        if isinstance(node, dict):
            ref = node.get("$ref")
            if isinstance(ref, str):
                utilises.add(ref.rsplit("/", 1)[-1])
            for valeur in node.values():
                collecter_refs(valeur)
        elif isinstance(node, list):
            for valeur in node:
                collecter_refs(valeur)

    collecter_refs(schema)
    for nom in [n for n in defs if n not in utilises]:
        del defs[nom]
    if not defs:
        schema.pop("$defs", None)
    return schema


def _injecter_enums(schema: dict[str, Any], agent: str, cles_registre: Iterable[str]) -> None:
    """Injects the enums: the agent's `statut`, plus `categorie` (from the registry's
    `classification.*` logical keys) and `urgence` for the classification agent."""
    props: dict[str, Any] = schema["properties"]
    props["statut"]["enum"] = _enum_statuts(agent)
    if agent == AGENT_CLASSIFICATION:
        message = schema["$defs"]["MessageClasse"]["properties"]
        message["categorie"]["enum"] = sorted(
            c for c in cles_registre if c.startswith(_PREFIXE_CLASSIFICATION)
        )
        message["urgence"]["enum"] = _ENUM_URGENCES


def _enum_statuts(agent: str) -> list[str]:
    model = _MODELES_PAR_AGENT[agent]
    return list(model.model_fields["statut"].annotation.__args__)


def schema_agent_strict(agent: str, cles_registre: Iterable[str]) -> dict[str, Any]:
    """Full strict JSON-schema response format for a managed agent, ready for the Agents API:
    `{"type": "json_schema", "json_schema": {"name", "strict": True, "schema"}}`."""
    if agent not in _MODELES_PAR_AGENT:
        raise AgentInconnuError(f"agent inconnu : {agent!r}")
    payload = _schema_payload(_MODELES_PAR_AGENT[agent])
    _injecter_enums(payload, agent, cles_registre)
    return {
        "type": "json_schema",
        "json_schema": {
            "name": f"synthese_{agent}",
            "strict": True,
            "schema": payload,
        },
    }

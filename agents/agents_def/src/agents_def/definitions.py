"""Managed agent definitions (TSK16): versioned prompts + strict structured output
(schemas from contracts, TSK09) with dynamic enums from the label registry, and the
Gmail tool allow-list. Deployed with `agents deploy` (D4)."""

import importlib.resources as resources
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml
from pydantic import BaseModel, Field

from contracts.models import SyntheseClassification, SyntheseSpam
from contracts.schemas import schema_agent_strict

TOOLS_ALLOW_LIST: tuple[str, ...] = (
    "search_threads",
    "get_thread",
    "get_message",
    "label_message",
    "list_labels",
)

_URGENCES = ["haute", "moyenne", "basse"]
_PREFIXE_CLASSIFICATION = "classification."


@dataclass(frozen=True)
class AgentDef:
    name: str
    prompt: str
    prompt_file: str
    tools: tuple[str, ...]
    response_format: dict[str, Any]
    output_model: type[BaseModel]


def modele_sortie(nom: str, cles: list[str]) -> type[BaseModel]:
    """Pydantic output model of an agent (strict structured output via `output_type=`).

    The dynamic enums (categories from the registry) are carried by `response_format`
    and injected in the prompt; the Pydantic model enforces the overall shape.
    """
    return SyntheseClassification if nom == "classification" else SyntheseSpam


def charger_cles_registre(config_dir: Path) -> list[str]:
    """Logical keys of the label registry, from the embedded config/labels.yaml."""
    with open(Path(config_dir) / "labels.yaml", encoding="utf-8") as f:
        return sorted((yaml.safe_load(f) or {}).get("libelles", {}).keys())


def _lire_prompt(nom: str) -> tuple[str, str]:
    ref = resources.files("agents_def").joinpath("prompts").joinpath(f"{nom}.md")
    return ref.read_text(encoding="utf-8"), f"agents_def/prompts/{nom}.md"


def _rendre_prompt(nom: str, cles: list[str]) -> tuple[str, str]:
    brut, chemin = _lire_prompt(nom)
    categories = "\n".join(f"- `{c}`" for c in cles if c.startswith(_PREFIXE_CLASSIFICATION))
    urgences = ", ".join(f"`{u}`" for u in _URGENCES)
    return brut.format(categories=categories, urgences=urgences), chemin


def lister_agents(config_dir: Path) -> dict[str, AgentDef]:
    """The two managed agents (spam, classification) with their strict response schema
    built from the registry's logical keys."""
    cles = charger_cles_registre(config_dir)
    agents: dict[str, AgentDef] = {}
    for nom in ("spam", "classification"):
        prompt, prompt_file = _rendre_prompt(nom, cles)
        agents[nom] = AgentDef(
            name=nom,
            prompt=prompt,
            prompt_file=prompt_file,
            tools=TOOLS_ALLOW_LIST,
            response_format=schema_agent_strict(nom, cles),
            output_model=modele_sortie(nom, cles),
        )
    return agents


definir_agents = lister_agents

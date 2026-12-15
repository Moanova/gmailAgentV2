"""Managed agent `classification` (TSK16)."""

from pathlib import Path

import mistralai.agents as agents
from agents_def import lister_agents

_CONFIG = Path(__file__).resolve().parent.parent / "config"
_DEF = lister_agents(_CONFIG)["classification"]

agent = agents.Agent(
    model="mistral-large-latest",
    name="classification",
    instructions=_DEF.prompt,
    connectors=[agents.connector("gmail")],
    output_type=_DEF.output_model,
)

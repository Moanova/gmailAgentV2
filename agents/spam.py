"""Managed agent `spam` (TSK16): prompt + strict schema + Gmail allow-list from agents-def."""

from pathlib import Path

import mistralai.agents as agents
from agents_def import lister_agents

_CONFIG = Path(__file__).resolve().parent.parent / "config"
_DEF = lister_agents(_CONFIG)["spam"]

agent = agents.Agent(
    model="mistral-large-latest",
    name="spam",
    instructions=_DEF.prompt,
    connectors=[agents.connector("gmail")],
    output_type=_DEF.output_model,
)

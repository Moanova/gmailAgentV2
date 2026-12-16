"""Managed agent `spam` (TSK16): prompt + strict schema + Gmail allow-list from agents-def.

The agent is deployed non-hardened and calls Gmail through the shared workspace credential named
by AGENT_GMAIL_CREDENTIAL (TSK30): it is invoked by the app worker, not on behalf of a session
user, so OBO/hardening does not apply and session start cannot fail on a missing user identity."""

import os
from pathlib import Path

import mistralai.agents as agents
from agents_def import lister_agents

_CONFIG = Path(__file__).resolve().parent / "config"
_DEF = lister_agents(_CONFIG)["spam"]

agent = agents.Agent(
    model="mistral-large-latest",
    name="spam",
    instructions=_DEF.prompt,
    connectors=[
        agents.connector("gmail", credentials_name=os.environ.get("AGENT_GMAIL_CREDENTIAL") or None)
    ],
    output_type=_DEF.output_model,
)

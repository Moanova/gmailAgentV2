"""TSK30: production ServiceAgents — one-shot sessions towards the managed agents deployed
with `mistral agents deploy` (spam, classification), via the Agents SDK. Agent name -> agent id
mapping comes from env (AGENT_SPAM_ID / AGENT_CLASSIFICATION_ID, worker module). 429/5xx are
translated to ErreurTemporaire (retry is handled by AppelsAgents); the session is cancelled on
finish by the caller."""

import os
from collections.abc import Callable
from pathlib import Path
from typing import Any

from mistralai.agents import APIStatusError
from mistralai import agents as sdk_agents

from worker.agents_client import ErreurTemporaire, SessionAgent


def _cle_api() -> str | None:
    """API key for the Agents control plane. MISTRAL_API_KEY is reserved on a workflows
    worker (platform identity), so read the service-account token file the platform injects
    (MISTRAL_SA_TOKEN_PATH) first, then the env var."""
    token_path = os.environ.get("MISTRAL_SA_TOKEN_PATH", "").strip()
    if token_path and Path(token_path).is_file():
        return Path(token_path).read_text(encoding="utf-8").strip()
    return os.environ.get("MISTRAL_API_KEY") or None


def _charger_agent(agent_id: str) -> Any:
    return sdk_agents.Agent.load_from(agent_id=agent_id, api_key=_cle_api())


class _SessionProd:
    def __init__(self, session: Any) -> None:
        self._session = session

    def run(self, entree: str) -> str:
        try:
            tour = self._session.run(entree)
        except APIStatusError as e:
            if e.status_code == 429 or e.status_code >= 500:
                raise ErreurTemporaire(f"HTTP {e.status_code} agents API") from e
            raise
        texte = getattr(tour, "text", None)
        if not isinstance(texte, str):
            raise RuntimeError("agent turn not completed or without text")
        return texte

    def cancel(self) -> None:
        self._session.cancel()


class ServiceAgentsProd:
    def __init__(
        self, ids_agents: dict[str, str], chargeur: Callable[[str], Any] | None = None
    ) -> None:
        self._ids = ids_agents
        self._chargeur = chargeur or _charger_agent

    def creer_session(self, agent: str) -> SessionAgent:
        if agent not in self._ids:
            raise ValueError(f"agent inconnu: {agent}")
        handle = self._chargeur(self._ids[agent])
        return _SessionProd(handle.create_session())


def service_agents_prod_depuis_env(
    chargeur: Callable[[str], Any] | None = None,
) -> ServiceAgentsProd:
    from env.managed_agents import env

    return ServiceAgentsProd(
        {"spam": env.agent_spam_id, "classification": env.agent_classification_id},
        chargeur=chargeur,
    )

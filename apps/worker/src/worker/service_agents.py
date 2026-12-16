"""TSK30: production ServiceAgents — one-shot sessions towards the managed agents deployed
with `mistral agents deploy` (spam, classification), via the Agents SDK. Agent name -> agent id
mapping comes from env (AGENT_SPAM_ID / AGENT_CLASSIFICATION_ID, worker module). 429/5xx are
translated to ErreurTemporaire (retry is handled by AppelsAgents); the session is cancelled on
finish by the caller."""

import asyncio
import contextvars
import inspect
import os
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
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


def _client_agents_depuis_workflow() -> Any | None:
    """Agents SDK client sharing the HTTP transport of the workflow's Mistral client
    (RunAs.AUTO): inside an on-behalf-of workflow that transport carries the triggering user's
    identity, which a hardened agent session needs for its connectors. Outside a workflow
    (tests, local) this raises and we fall back to the API key."""
    try:
        from mistralai.workflows.client import get_mistral_client

        http = get_mistral_client().sdk_configuration.async_client
        if http is None:
            return None
        return sdk_agents.Client(async_client=http)
    except Exception:
        return None


def _charger_agent(agent_id: str) -> Any:
    client = _client_agents_depuis_workflow()
    if client is not None:
        return sdk_agents.Agent.load_from(agent_id=agent_id, client=client)
    return sdk_agents.Agent.load_from(agent_id=agent_id, api_key=_cle_api())


def _run_sync(awaitable: Any) -> Any:
    """Run an SDK coroutine from sync code (the run orchestration is sync; the activity's
    event loop must not be blocked, so the coroutine runs in its own loop in a short-lived
    thread). The current context is copied so workflow contextvars (OBO identity) survive the
    thread hop. Non-awaitables (test fakes) are returned as-is."""
    if not inspect.isawaitable(awaitable):
        return awaitable
    ctx = contextvars.copy_context()
    with ThreadPoolExecutor(max_workers=1) as ex:
        return ex.submit(lambda: ctx.run(asyncio.run, awaitable)).result()


class _SessionProd:
    def __init__(self, session: Any) -> None:
        self._session = session

    def run(self, entree: str) -> str:
        try:
            tour = _run_sync(self._session.run(entree))
        except APIStatusError as e:
            if e.status_code == 429 or e.status_code >= 500:
                raise ErreurTemporaire(f"HTTP {e.status_code} agents API") from e
            raise
        texte = getattr(tour, "text", None)
        if not isinstance(texte, str):
            raise RuntimeError("agent turn not completed or without text")
        return texte

    def cancel(self) -> None:
        _run_sync(self._session.cancel())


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
        return _SessionProd(_run_sync(handle.start_session()))


def service_agents_prod_depuis_env(
    chargeur: Callable[[str], Any] | None = None,
) -> ServiceAgentsProd:
    from env.managed_agents import env

    return ServiceAgentsProd(
        {"spam": env.agent_spam_id, "classification": env.agent_classification_id},
        chargeur=chargeur,
    )

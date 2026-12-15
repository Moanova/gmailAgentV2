"""Agent calls from the worker (TSK17): one-shot session per run and per agent,
cancelled on finish (even on error); retry 3x with exponential backoff + jitter (base 2 s)
on 429/5xx; synthesis parsed (extraire_json) and validated (C1-C6)."""

import random
import time
from typing import Callable, Protocol

from contracts import Meta, SyntheseEtape
from validation import SyntheseInvalideError, extraire_json, valider_synthese
from pydantic import TypeAdapter

MAX_TENTATIVES = 3
BASE_BACKOFF_S = 2.0


class ErreurTemporaire(RuntimeError):
    """429/5xx from the agents API: worth retrying."""


class SessionAgent(Protocol):
    def run(self, entree: str) -> str: ...

    def cancel(self) -> None: ...


class ServiceAgents(Protocol):
    """Agents API backend (Sessions API in prod, mocked in tests)."""

    def creer_session(self, agent: str) -> SessionAgent: ...


_DORMIR: Callable[[float], None] = time.sleep


class AppelsAgents:
    def __init__(
        self,
        *,
        service: ServiceAgents,
        dormir: Callable[[float], None] | None = None,
        max_tentatives: int = MAX_TENTATIVES,
        base_backoff_s: float = BASE_BACKOFF_S,
    ) -> None:
        self._service = service
        self._dormir = dormir or _DORMIR
        self._max = max_tentatives
        self._base = base_backoff_s

    def _run_avec_retry(self, session: SessionAgent, entree: str) -> str:
        for tentative in range(1, self._max + 1):
            try:
                return session.run(entree)
            except ErreurTemporaire:
                if tentative == self._max:
                    raise
                delai = self._base * (2 ** (tentative - 1)) * (1 + random.uniform(0, 0.5))
                self._dormir(delai)
        raise ErreurTemporaire("tentatives épuisées")

    def executer(self, agent: str, meta: Meta, entree: str, *, ids_reels: set[str]) -> SyntheseEtape:
        """One-shot agent call for one step; see :func:`executer_synthese`."""
        return executer_synthese(self, agent, meta, entree, ids_reels=ids_reels)


def executer_synthese(
    appels: AppelsAgents,
    agent: str,
    meta: Meta,
    entree: str,
    *,
    ids_reels: set[str],
) -> SyntheseEtape:
    """One-shot session with the managed agent, cancelled on finish (even on error);
    the answer is parsed as JSON and validated (C1-C6)."""
    session = appels._service.creer_session(agent)
    try:
        brut = appels._run_avec_retry(session, entree)
        payload = extraire_json(brut)
        payload = {**payload, "meta": meta.model_dump(mode="json"), "agent": agent}
        synthese = TypeAdapter(SyntheseEtape).validate_python(payload)
        valider_synthese(synthese, ids_reels)
        return synthese
    except SyntheseInvalideError:
        raise
    finally:
        session.cancel()

"""Runs API service (TSK21): list runs, get report, start a run ({mode}), cancel a run.
Métriques per run persisted in the report (D5, D12)."""

import uuid
from datetime import UTC, datetime
from typing import Annotated, Any, Protocol

from fastapi import Depends
from sqlmodel import Session, desc, select

from db.models.gmailagent import Metrique, Rapport, Run


def get_session() -> Session:
    from db.engine import session as prod_session

    return prod_session()


class LanceurWorkflow(Protocol):
    """Starts/cancels the sorting-run workflow on the worker (mocked in tests)."""

    def lancer(self, run_id: str, mode: str) -> None: ...

    def annuler(self, run_id: str) -> None: ...


class LanceurWorkflows:
    """Production launcher: starts/cancels `run-tri` executions on the app's worker
    deployment (WORKFLOWS_DEPLOYMENT_NAME), naming each execution with the run_id."""

    def __init__(self, deployment_name: str | None) -> None:
        self._deployment_name = deployment_name

    def lancer(self, run_id: str, mode: str) -> None:
        import asyncio

        asyncio.run(self._lancer_async(run_id, mode))

    def annuler(self, run_id: str) -> None:
        import asyncio

        asyncio.run(self._annuler_async(run_id))

    async def _lancer_async(self, run_id: str, mode: str) -> None:
        from utils.mistral import caller_credentials

        cred = caller_credentials()
        if cred is not None:
            # run-tri is on_behalf_of=True: start it as the calling user (gateway SSO token),
            # not as the app's service account, so the worker gets a triggering user identity
            # and can open hardened agent sessions (TSK30).
            from mistralai.client import Mistral

            client = Mistral(api_key=cred.token, server_url=cred.server_url)
        else:
            from mistralai_capabilities.workflows import client as workflows_client

            client = await workflows_client.get_client()
        await client.workflows.execute_workflow_async(
            workflow_identifier="run-tri",
            execution_id=run_id,
            input={"mode": mode, "run_id": run_id},
            wait_for_result=False,
            deployment_name=self._deployment_name,
        )

    async def _annuler_async(self, run_id: str) -> None:
        from mistralai_capabilities.workflows import client as workflows_client

        client = await workflows_client.get_client()
        await client.workflows.executions.cancel_workflow_execution_async(execution_id=run_id)


def get_lanceur() -> LanceurWorkflow:
    """Production launcher via the app's workflows deployment; overridden in tests."""
    from env.workflows import env as workflows_env

    return LanceurWorkflows(workflows_env.deployment_name)


LanceurDB = Annotated[LanceurWorkflow, Depends(get_lanceur)]
SessionDB = Annotated[Session, Depends(get_session)]

MODES_VALIDES = ("dry-run", "reel")


class ModeInvalideError(ValueError):
    pass


def lister_runs(session: Session) -> list[dict[str, Any]]:
    runs = session.exec(select(Run).order_by(desc(Run.demarre_a))).all()
    metriques = {
        m.run_id: m for m in session.exec(select(Metrique)).all()
    }
    return [
        {
            "run_id": r.run_id,
            "mode": r.mode,
            "statut": r.statut,
            "demarre_a": r.demarre_a.isoformat(),
            "termine_a": r.termine_a.isoformat() if r.termine_a else None,
            "erreur": r.erreur,
            "metriques": (
                {
                    "duree_s": m.duree_s,
                    "tokens_entree": m.tokens_entree,
                    "tokens_sortie": m.tokens_sortie,
                    "tokens_cache": m.tokens_cache,
                }
                if (m := metriques.get(r.run_id))
                else None
            ),
        }
        for r in runs
    ]


def get_rapport(session: Session, run_id: str) -> dict[str, Any]:
    rapport = session.get(Rapport, run_id)
    if rapport is None:
        return {}
    return rapport.rapport


def lancer_run(session: Session, lanceur: LanceurWorkflow, mode: str = "dry-run") -> dict[str, Any]:
    if mode not in MODES_VALIDES:
        raise ModeInvalideError(f"mode invalide : {mode!r} (attendu : {'/'.join(MODES_VALIDES)})")
    run_id = uuid.uuid4().hex
    run = Run(run_id=run_id, mode=mode, statut="en_cours", demarre_a=datetime.now(UTC))
    session.add(run)
    session.commit()
    lanceur.lancer(run_id, mode)
    return {"run_id": run_id, "mode": mode, "statut": "en_cours"}


def annuler_run(session: Session, lanceur: LanceurWorkflow, run_id: str) -> dict[str, Any]:
    """cancel/terminate (D11): the run is marked cancelled in Postgres, then the workflow
    execution (named with the run_id) is cancelled via the platform API. Best-effort: a run
    that already finished has no execution to cancel."""
    run = session.get(Run, run_id)
    if run is not None:
        run.statut = "annule"
        run.termine_a = datetime.now(UTC)
        session.add(run)
        session.commit()
    try:
        lanceur.annuler(run_id)
    except Exception:
        pass  # exécution déjà terminée ou inexistante : le statut Postgres fait foi
    return {"run_id": run_id, "statut": run.statut if run else "inconnu"}

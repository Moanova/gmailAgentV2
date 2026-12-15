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
    """Starts the sorting-run workflow on the worker (mocked in tests)."""

    def lancer(self, run_id: str, mode: str) -> None: ...


def get_lanceur() -> LanceurWorkflow:
    """Production launcher via the app's workflows deployment; overridden in tests."""
    raise NotImplementedError("branchement workflows (WORKFLOWS_DEPLOYMENT_NAME) en phase 6/7")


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


def annuler_run(session: Session, run_id: str) -> dict[str, Any]:
    """cancel/terminate (D11): the run is marked cancelled; the workflow is cancelled via the
    platform API by the caller side."""
    run = session.get(Run, run_id)
    if run is not None:
        run.statut = "annule"
        run.termine_a = datetime.now(UTC)
        session.add(run)
        session.commit()
    return {"run_id": run_id, "statut": run.statut if run else "inconnu"}

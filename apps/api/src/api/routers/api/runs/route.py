"""Runs endpoints (TSK21): GET /runs, GET /runs/{id}/rapport, POST /runs, POST /runs/{id}/cancel."""

from typing import Any

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from api.runs.service import (
    LanceurDB,
    ModeInvalideError,
    SessionDB,
    annuler_run,
    get_rapport,
    lancer_run,
    lister_runs,
)

router = APIRouter()


class LancerRunBody(BaseModel):
    mode: str = "dry-run"
    run_id: str | None = None


class RunOut(BaseModel):
    run_id: str
    mode: str
    statut: str
    demarre_a: str | None = None
    termine_a: str | None = None
    erreur: str | None = None
    metriques: dict[str, Any] | None = None


class RapportOut(BaseModel):
    run_id: str
    rapport: dict[str, Any]


@router.get("")
def liste_runs(session: SessionDB) -> list[RunOut]:
    return [RunOut(**r) for r in lister_runs(session)]


@router.get("/{run_id}/rapport")
def rapport_run(run_id: str, session: SessionDB) -> RapportOut:
    return RapportOut(run_id=run_id, rapport=get_rapport(session, run_id))


@router.post("")
def post_run(body: LancerRunBody, session: SessionDB, lanceur: LanceurDB) -> RunOut:
    try:
        r = lancer_run(session, lanceur, body.mode)
    except ModeInvalideError as e:
        raise HTTPException(status_code=400, detail=str(e)) from e
    return RunOut(**r)


@router.post("/{run_id}/cancel")
def post_cancel(run_id: str, session: SessionDB, lanceur: LanceurDB) -> RunOut:
    r = annuler_run(session, lanceur, run_id)
    return RunOut(run_id=r["run_id"], mode="", statut=r["statut"])

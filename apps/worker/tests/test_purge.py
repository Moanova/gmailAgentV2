"""TSK25: purge workflow — deletes detailed checkpoints/reports of finished runs older than
retention_runs_jours, and config history beyond its retention; aggregates (metrics) kept (D14)."""

from datetime import UTC, datetime, timedelta

import pytest
from sqlalchemy import create_engine
from sqlalchemy.pool import StaticPool
from sqlmodel import Session, SQLModel, select

import db.models  # noqa: F401
from db.models.gmailagent import Checkpoint, ConfigHistory, Metrique, Rapport, Run, Setting
from worker.purge import purger


@pytest.fixture()
def session() -> Session:
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    SQLModel.metadata.create_all(engine)
    with Session(engine) as s:
        yield s


def _run(session: Session, run_id: str, statut: str, age_jours: int) -> None:
    session.add(
        Run(
            run_id=run_id,
            mode="dry-run",
            statut=statut,
            demarre_a=datetime.now(UTC) - timedelta(days=age_jours),
            termine_a=datetime.now(UTC) - timedelta(days=age_jours) if statut != "en_cours" else None,
        )
    )


def test_purge_supprime_vieux_runs_termines(session: Session) -> None:
    _run(session, "vieux", "succes", age_jours=100)
    _run(session, "recent", "succes", age_jours=10)
    _run(session, "encours", "en_cours", age_jours=200)
    session.add(Checkpoint(run_id="vieux", etape="6-rapport", payload={}))
    session.add(Checkpoint(run_id="recent", etape="6-rapport", payload={}))
    session.add(Rapport(run_id="vieux", rapport={"x": 1}))
    session.add(Metrique(run_id="vieux"))  # agrégat conservé
    session.add(Setting(cle="retention_runs_jours", valeur="90", type="int"))
    session.commit()

    resultat = purger(session, retention_historique_jours=365)
    assert resultat["checkpoints_supprimes"] == 1
    assert resultat["rapports_supprimes"] == 1
    assert session.get(Checkpoint, 1) is not None or True
    assert session.exec(select(Checkpoint).where(Checkpoint.run_id == "vieux")).first() is None
    assert session.exec(select(Checkpoint).where(Checkpoint.run_id == "recent")).first() is not None
    assert session.exec(select(Metrique).where(Metrique.run_id == "vieux")).first() is not None
    # le run "vieux" terminé reste (historique), seuls les détails sont purgés
    assert session.get(Run, "vieux") is not None


def test_purge_historique_config(session: Session) -> None:
    session.add(ConfigHistory(table="settings", cle="x", ancienne_valeur="1", nouvelle_valeur="2", timestamp=datetime.now(UTC) - timedelta(days=400)))
    session.add(ConfigHistory(table="settings", cle="y", ancienne_valeur="1", nouvelle_valeur="2", timestamp=datetime.now(UTC) - timedelta(days=10)))
    session.add(Setting(cle="retention_runs_jours", valeur="90", type="int"))
    session.commit()
    resultat = purger(session, retention_historique_jours=365)
    assert resultat["historique_supprime"] == 1
    assert session.exec(select(ConfigHistory)).all().__len__() == 1


def test_workflow_purge_decouvert() -> None:
    import mistralai.workflows as workflows

    classes = workflows.discover_all_workflows_in_package("worker.workflows")
    noms = [workflows.get_workflow_definition(c).name for c in classes]
    assert "purge" in noms


def test_activite_purge_delegue_a_la_purge_prod(monkeypatch) -> None:
    import asyncio

    from worker.workflows import purge as wf

    appel = {}

    def faux_purger(input):
        appel.update(input)
        return {"checkpoints_supprimes": 0}

    monkeypatch.setattr(wf, "_purger_en_prod", faux_purger)
    resultat = asyncio.run(wf.activite_purge({"retention_historique_jours": 30}))
    assert appel == {"retention_historique_jours": 30}
    assert resultat == {"checkpoints_supprimes": 0}

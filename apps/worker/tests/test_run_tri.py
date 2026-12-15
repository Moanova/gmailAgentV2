"""TSK18: sorting-run workflow (steps 0-6) — durable orchestration on injected deps,
dry-run journaling (rule E), C1-C6 rejections -> echec_technique, checkpoints + final report."""

import pytest
from sqlalchemy import create_engine
from sqlalchemy.pool import StaticPool
from sqlmodel import Session, SQLModel, select

import db.models  # noqa: F401
from contracts import MessageClasse, Meta, MessageLu, RapportFinal, ResumeRun, SyntheseClassification, SyntheseSpam
from db.models.gmailagent import Checkpoint, Metrique, Run
from validation import SyntheseInvalideError
from worker.run_tri import DependancesRun, orchestrer_run


class FauxAppels:
    def __init__(self, syntheses: dict | None = None, erreur: Exception | None = None) -> None:
        self._syntheses = syntheses or {}
        self._erreur = erreur
        self.appels: list[str] = []

    def executer(self, agent: str, meta: Meta, entree: str, ids_reels: set[str]):
        self.appels.append(agent)
        if self._erreur:
            raise self._erreur
        return self._syntheses[agent]


class FauxOutils:
    def __init__(self) -> None:
        self.journal_dry_run: list = []
        self.appels: list = []

    def appeler(self, outil: str, **args):
        self.appels.append(outil)
        if outil == "label_message" and getattr(self, "mode", "dry-run") == "dry-run":
            self.journal_dry_run.append((outil, args))
            return {"dry_run": True}
        return {"ok": True}


class FauxResolveur:
    def resoudre(self, cle: str) -> str:
        return f"ID-{cle}"


@pytest.fixture()
def session() -> Session:
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    SQLModel.metadata.create_all(engine)
    with Session(engine) as s:
        yield s


def _synthese_spam() -> SyntheseSpam:
    return SyntheseSpam(
        statut="deplaces",
        messages=[MessageLu(id="m1", objet="o", expediteur="e@x", motif="newsletter connue")],
        meta=Meta(run_id="run-1", etape="1-spam", agent="spam"),
    )


def _synthese_classification() -> SyntheseClassification:
    return SyntheseClassification(
        statut="synthese",
        messages=[MessageClasse(
            id="m1", objet="o", expediteur="e@x", motif="facture",
            categorie="classification.facture", urgence="haute",
            message_id_rfc="abc@x.com", empreinte="c" * 64,
        )],
        meta=Meta(run_id="run-1", etape="3-classification", agent="classification"),
    )


def _deps(session: Session, appels, mode: str = "dry-run") -> DependancesRun:
    outils = FauxOutils()
    outils.mode = mode
    return DependancesRun(outils=outils, appels=appels, session=session, resolveur=FauxResolveur())


def test_run_complet_dry_run(session: Session) -> None:
    deps = _deps(session, FauxAppels({"spam": _synthese_spam(), "classification": _synthese_classification()}))
    rapport = orchestrer_run(deps, mode="dry-run", run_id="run-1")
    assert isinstance(rapport, RapportFinal)
    assert rapport.statut_global == "succes"
    run = session.get(Run, "run-1")
    assert run is not None and run.statut == "succes"
    checkpoints = session.exec(select(Checkpoint).where(Checkpoint.run_id == "run-1")).all()
    assert len(checkpoints) >= 2  # initial + final
    assert deps.outils.journal_dry_run  # écritures journalisées, non exécutées


def test_rejet_c6_vers_echec_technique(session: Session) -> None:
    deps = _deps(session, FauxAppels(erreur=SyntheseInvalideError("C6: écart empreinte")))
    rapport = orchestrer_run(deps, mode="dry-run", run_id="run-1")
    assert rapport.statut_global == "echec_partiel"
    assert rapport.etape_fautive
    run = session.get(Run, "run-1")
    assert run.statut == "echec_technique"


def test_mode_reel_execute_les_ecritures(session: Session) -> None:
    deps = _deps(session, FauxAppels({"spam": _synthese_spam(), "classification": _synthese_classification()}), mode="reel")
    orchestrer_run(deps, mode="reel", run_id="run-1")
    assert deps.outils.journal_dry_run == []
    assert "label_message" in deps.outils.appels


def test_metrique_duree_reelle_persistee(session: Session) -> None:
    """TSK26 (D5): the persisted per-run metric carries the real duration, not 0."""
    deps = _deps(session, FauxAppels({"spam": _synthese_spam(), "classification": _synthese_classification()}))
    orchestrer_run(deps, mode="dry-run", run_id="run-1")
    run = session.get(Run, "run-1")
    metrique = session.exec(select(Metrique).where(Metrique.run_id == "run-1")).one()
    assert run.termine_a is not None
    assert metrique.duree_s == pytest.approx((run.termine_a - run.demarre_a).total_seconds())


def test_reprise_depuis_checkpoint_ne_rejoue_pas(session: Session) -> None:
    from db.models.gmailagent import Checkpoint
    from datetime import UTC, datetime

    session.add(Run(run_id="run-1", mode="dry-run", statut="en_cours"))
    session.add(Checkpoint(run_id="run-1", etape="2-spam", payload={}, timestamp=datetime.now(UTC)))
    session.commit()
    appels = FauxAppels({"classification": _synthese_classification()})
    deps = _deps(session, appels)
    rapport = orchestrer_run(deps, mode="dry-run", run_id="run-1")
    assert rapport.statut_global == "succes"
    assert appels.appels == ["classification"]  # spam non rejoué


def test_interrompre_run(session: Session) -> None:
    from worker.run_tri import interrompre_run

    session.add(Run(run_id="run-9", mode="dry-run", statut="en_cours"))
    session.commit()
    interrompre_run(session, "run-9", "annule")
    assert session.get(Run, "run-9").statut == "annule"

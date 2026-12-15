"""Sorting-run workflow orchestration (TSK18, steps 0-6).

Step 0: run row + initial checkpoint in Postgres (run_id = Studio execution_id).
Steps 1-2: spam (read via tools, agent synthesis, C1-C6 validation, label writes).
Steps 3-4: classification (same + dedup keys, C6 recalculated before any write).
Step 5: stub (dedup out of scope, D8).
Step 6: final report + metrics + final checkpoint.
C1-C6 rejections -> `echec_technique` logged, run stopped. Input normalized {mode, run_id?} (D9, D10).
"""

from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Any, Protocol

from contracts import Meta, RapportFinal, ResumeRun, SyntheseEtape
from db.models.gmailagent import Checkpoint, Metrique, Rapport, Run
from sqlmodel import Session
from validation import SyntheseInvalideError

ETAPE_DEMARRAGE = "0-demarrage"
ETAPE_SPAM = "2-spam"
ETAPE_CLASSIFICATION = "4-classification"
ETAPE_RAPPORT = "6-rapport"


class Outils(Protocol):
    def appeler(self, outil: str, **args: Any) -> dict[str, Any]: ...

    @property
    def journal_dry_run(self) -> list: ...


class Appels(Protocol):
    def executer(self, agent: str, meta: Meta, entree: str, ids_reels: set[str]) -> SyntheseEtape: ...


class Resolveur(Protocol):
    def resoudre(self, cle_logique: str) -> str: ...


@dataclass
class DependancesRun:
    outils: Outils
    appels: Appels
    session: Session
    resolveur: Resolveur


def _checkpoint(session: Session, run_id: str, etape: str, payload: dict[str, Any]) -> None:
    session.add(
        Checkpoint(run_id=run_id, etape=etape, payload=payload, timestamp=datetime.now(UTC))
    )
    session.commit()


def _ecrire_libelles(deps: DependancesRun, run_id: str, ids: list[str], cles: list[str]) -> None:
    """Writes labels, idempotently: a label already on the message is not re-applied
    (queries built from the registry, D11 — a resumed run never doubles a write)."""
    for id_msg in ids:
        actuels = set(deps.outils.appeler("get_message", id=id_msg).get("labelIds", []))
        manquants = [deps.resolveur.resoudre(c) for c in cles]
        manquants = [l for l in manquants if l not in actuels]
        if manquants:
            deps.outils.appeler("label_message", id=id_msg, ajouter=manquants)


def _dernier_checkpoint(session: Session, run_id: str) -> str | None:
    from sqlmodel import desc, select

    cp = session.exec(
        select(Checkpoint.etape).where(Checkpoint.run_id == run_id).order_by(desc(Checkpoint.id))
    ).first()
    return cp


def interrompre_run(session: Session, run_id: str, statut: str = "annule") -> None:
    """Marks a run as interrupted (cancel/terminate, D11)."""
    run = session.get(Run, run_id)
    if run is not None:
        run.statut = statut
        run.termine_a = datetime.now(UTC)
        session.add(run)
        session.commit()


def orchestrer_run(deps: DependancesRun, *, mode: str, run_id: str) -> RapportFinal:
    """Runs steps 0-6 of the sorting run; resumes after the last validated checkpoint (D11);
    returns the final report."""
    session = deps.session
    run = session.get(Run, run_id)
    if run is None:
        run = Run(run_id=run_id, mode=mode, statut="en_cours", demarre_a=datetime.now(UTC))
        session.add(run)
        session.commit()
        _checkpoint(session, run_id, ETAPE_DEMARRAGE, {"mode": mode})
    dernier = _dernier_checkpoint(session, run_id)

    meta = Meta(run_id=run_id, etape="run", agent="orchestrateur")
    synthese_spam = None
    synthese_classification = None
    statut_global = "succes"
    etape_fautive: str | None = None
    try:
        if dernier != ETAPE_SPAM:
            synthese_spam = deps.appels.executer("spam", meta, "", ids_reels=set())
            _checkpoint(session, run_id, ETAPE_SPAM, synthese_spam.model_dump(mode="json"))
        if synthese_spam is not None and synthese_spam.statut == "deplaces":
            _ecrire_libelles(
                deps, run_id, [m.id for m in synthese_spam.messages],
                ["suivi.valide-spam", "suivi.traite"],
            )

        synthese_classification = deps.appels.executer(
            "classification", meta, "", ids_reels=set()
        )
        _checkpoint(
            session, run_id, ETAPE_CLASSIFICATION, synthese_classification.model_dump(mode="json")
        )
        # étape 5 (dédoublonnage) : stub, hors périmètre D8

        rapport = RapportFinal(
            meta=meta,
            synthese_spam=synthese_spam,
            synthese_classification=synthese_classification,
            resume=ResumeRun(
                spam_deplaces=len(synthese_spam.messages) if synthese_spam else 0
            ),
            statut_global=statut_global,
        )
    except SyntheseInvalideError as e:
        statut_global = "echec_partiel"
        etape_fautive = "validation"
        run.statut = "echec_technique"
        run.erreur = str(e)
        rapport = RapportFinal(
            meta=meta, statut_global=statut_global, etape_fautive=etape_fautive
        )
    else:
        run.statut = "succes"
        run.termine_a = datetime.now(UTC)

    fin = run.termine_a or datetime.now(UTC)
    session.add(Rapport(run_id=run_id, rapport=rapport.model_dump(mode="json")))
    session.add(Metrique(run_id=run_id, duree_s=(fin - run.demarre_a).total_seconds()))
    _checkpoint(session, run_id, ETAPE_RAPPORT, rapport.model_dump(mode="json"))
    session.commit()
    return rapport

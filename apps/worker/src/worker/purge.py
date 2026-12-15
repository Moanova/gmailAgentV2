"""Purge (TSK25, D14): deletes detailed checkpoints/reports of finished runs older than
`retention_runs_jours`, and config history older than its retention. Aggregates (metrics,
run rows) are kept. Gmail labels and secrets are never purged by the app."""

from datetime import UTC, datetime, timedelta
from typing import Any

from sqlmodel import Session, delete, select

from db.models.gmailagent import Checkpoint, ConfigHistory, Rapport, Run, Setting

RETENTION_HISTORIQUE_JOURS_DEFAUT = 365


def _retention_runs_jours(session: Session) -> int:
    s = session.get(Setting, "retention_runs_jours")
    try:
        return int(s.valeur) if s else 90
    except ValueError:
        return 90


def purger(session: Session, *, retention_historique_jours: int = RETENTION_HISTORIQUE_JOURS_DEFAUT) -> dict[str, Any]:
    """Purges detailed per-run data older than the retention; returns counts."""
    seuil = datetime.now(UTC) - timedelta(days=_retention_runs_jours(session))
    vieux_runs = session.exec(
        select(Run.run_id).where(Run.statut != "en_cours", Run.termine_a < seuil)
    ).all()
    checkpoints_supprimes = 0
    rapports_supprimes = 0
    if vieux_runs:
        checkpoints_supprimes = session.exec(
            delete(Checkpoint).where(Checkpoint.run_id.in_(vieux_runs))
        ).rowcount
        rapports_supprimes = session.exec(
            delete(Rapport).where(Rapport.run_id.in_(vieux_runs))
        ).rowcount
    seuil_histo = datetime.now(UTC) - timedelta(days=retention_historique_jours)
    historique_supprime = session.exec(
        delete(ConfigHistory).where(ConfigHistory.timestamp < seuil_histo)
    ).rowcount
    session.commit()
    return {
        "runs_purges": len(vieux_runs),
        "checkpoints_supprimes": checkpoints_supprimes,
        "rapports_supprimes": rapports_supprimes,
        "historique_supprime": historique_supprime,
    }

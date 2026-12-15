"""Admin configuration service (TSK13): labels/settings CRUD with config_history,
label migration via the Gmail connector. Auth is provided by the platform gateway."""

import re
import unicodedata
from datetime import UTC, datetime
from typing import Any, Annotated

from fastapi import Depends
from sqlmodel import Session, select

from db.models.gmailagent import ConfigHistory, Libelle, Setting

_PREFIXE_AGENT = "Agent/"
_SYSTEME = {"SPAM", "INBOX"}
_PATTERN_CLE = re.compile(r"^[a-z0-9-]+\.[a-z0-9-]+$")


def get_session() -> Session:
    """Production session provider; overridden in tests."""
    from db.engine import session as prod_session

    return prod_session()


SessionDB = Annotated[Session, Depends(get_session)]


class ConfigInvalideError(ValueError):
    """Invalid logical key or physical label."""


def update_label_gmail(ancien: str, nouveau: str) -> str:
    """Renames a physical label in Gmail via the connector; returns the label id.

    Placeholder for the connector call (phase 4 wiring); mocked in tests.
    """
    raise NotImplementedError("connecteur Gmail branché en phase 4 (TSK15)")


def _nfc(texte: str) -> str:
    return unicodedata.normalize("NFC", texte)


def _valider_cle(cle: str) -> None:
    if _PATTERN_CLE.fullmatch(cle) is None:
        raise ConfigInvalideError(f"clé logique invalide : {cle!r}")


def _valider_libelle(libelle: str) -> None:
    libelle = _nfc(libelle)
    if len(libelle) > 225:
        raise ConfigInvalideError("libellé > 225 caractères")
    if not libelle.startswith(_PREFIXE_AGENT) and libelle not in _SYSTEME:
        raise ConfigInvalideError(f"libellé hors préfixe Agent/ : {libelle!r}")


def _historiser(session: Session, table: str, cle: str, ancienne: str, nouvelle: str, acteur: str = "admin") -> None:
    session.add(
        ConfigHistory(
            table=table,
            cle=cle,
            ancienne_valeur=ancienne,
            nouvelle_valeur=nouvelle,
            timestamp=datetime.now(UTC),
            acteur=acteur,
        )
    )


def lister_libelles(session: Session) -> dict[str, dict[str, str]]:
    return {
        l.cle_logique: {"libelle": l.libelle_physique, "description": l.description}
        for l in session.exec(select(Libelle)).all()
    }


def put_libelle(session: Session, cle: str, libelle: str, description: str) -> Libelle:
    _valider_cle(cle)
    _valider_libelle(libelle)
    libelle = _nfc(libelle)
    existant = session.get(Libelle, cle)
    if existant is None:
        existant = Libelle(cle_logique=cle, libelle_physique=libelle, description=description)
        session.add(existant)
        _historiser(session, "libelles", cle, "", libelle)
    else:
        ancienne = existant.libelle_physique
        existant.libelle_physique = libelle
        existant.description = description
        _historiser(session, "libelles", cle, ancienne, libelle)
    session.commit()
    session.refresh(existant)
    return existant


def migrer_libelle(session: Session, cle: str, nouveau_libelle: str) -> Libelle:
    _valider_cle(cle)
    _valider_libelle(nouveau_libelle)
    nouveau_libelle = _nfc(nouveau_libelle)
    existant = session.get(Libelle, cle)
    if existant is None:
        raise ConfigInvalideError(f"clé inconnue : {cle!r}")
    ancien = existant.libelle_physique
    update_label_gmail(ancien, nouveau_libelle)
    existant.libelle_physique = nouveau_libelle
    _historiser(session, "libelles", cle, ancien, nouveau_libelle)
    session.commit()
    session.refresh(existant)
    return existant


def lister_settings(session: Session) -> dict[str, dict[str, str]]:
    return {
        s.cle: {"valeur": s.valeur, "type": s.type, "description": s.description}
        for s in session.exec(select(Setting)).all()
    }


def put_setting(session: Session, cle: str, valeur: str) -> Setting:
    existant = session.get(Setting, cle)
    if existant is None:
        existant = Setting(cle=cle, valeur=valeur, type="str", description="")
        session.add(existant)
        _historiser(session, "settings", cle, "", valeur)
    else:
        ancienne = existant.valeur
        existant.valeur = valeur
        _historiser(session, "settings", cle, ancienne, valeur)
    session.commit()
    session.refresh(existant)
    return existant


def lister_historique(session: Session) -> list[dict[str, Any]]:
    lignes = session.exec(select(ConfigHistory).order_by(ConfigHistory.id)).all()
    return [
        {
            "id": h.id,
            "table": h.table,
            "cle": h.cle,
            "ancienne_valeur": h.ancienne_valeur,
            "nouvelle_valeur": h.nouvelle_valeur,
            "timestamp": h.timestamp.isoformat(),
            "acteur": h.acteur,
        }
        for h in lignes
    ]

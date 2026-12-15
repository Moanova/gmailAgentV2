"""Seed of the app tables from the embedded config/*.yaml files (D2, D13).

Idempotent: existing rows are left untouched, only missing keys are inserted, so a redeploy
never overwrites administrator edits made through the admin UI.
"""

import unicodedata
from pathlib import Path
from typing import Any

import yaml
from sqlmodel import Session

from db.models.gmailagent import Libelle, Setting


def charger_config(config_dir: Path) -> dict[str, Any]:
    """Loads labels.yaml and settings.yaml from the embedded config directory."""
    with open(config_dir / "labels.yaml", encoding="utf-8") as f:
        labels = yaml.safe_load(f)
    with open(config_dir / "settings.yaml", encoding="utf-8") as f:
        settings = yaml.safe_load(f)
    return {"libelles": labels.get("libelles", {}), "settings": settings.get("settings", {})}


def _normaliser_libelle(valeur: str) -> str:
    return unicodedata.normalize("NFC", valeur)


def seed_initial(session: Session, config_dir: Path) -> None:
    """Inserts the embedded labels and settings that are not already present (idempotent)."""
    cfg = charger_config(config_dir)
    for cle, entry in cfg["libelles"].items():
        existe = session.get(Libelle, cle)
        if existe is None:
            session.add(
                Libelle(
                    cle_logique=cle,
                    libelle_physique=_normaliser_libelle(entry["libelle"]),
                    description=entry.get("description", ""),
                )
            )
    for cle, entry in cfg["settings"].items():
        existe = session.get(Setting, cle)
        if existe is None:
            session.add(
                Setting(
                    cle=cle,
                    valeur=str(entry["valeur"]),
                    type=entry.get("type", "str"),
                    description=entry.get("description", ""),
                )
            )
    session.commit()

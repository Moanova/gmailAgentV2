"""App tables of gmailAgent v2: label registry, settings, config history, runs, checkpoints,
reports and per-run metrics. Message content never persists here (ids, labels, fingerprints only).
"""

from datetime import UTC, datetime
from typing import Any

from sqlalchemy import JSON, Column
from sqlmodel import Field, SQLModel


def _maintenant() -> datetime:
    return datetime.now(UTC)


class Libelle(SQLModel, table=True):
    __tablename__ = "libelles"

    cle_logique: str = Field(primary_key=True, max_length=255)
    libelle_physique: str = Field(max_length=225)
    description: str = Field(default="", max_length=1024)


class Setting(SQLModel, table=True):
    __tablename__ = "settings"

    cle: str = Field(primary_key=True, max_length=255)
    valeur: str = Field(max_length=1024)
    type: str = Field(default="str", max_length=32)
    description: str = Field(default="", max_length=1024)


class ConfigHistory(SQLModel, table=True):
    __tablename__ = "config_history"

    id: int | None = Field(default=None, primary_key=True)
    table: str = Field(max_length=64)
    cle: str = Field(max_length=255)
    ancienne_valeur: str = Field(default="", max_length=1024)
    nouvelle_valeur: str = Field(default="", max_length=1024)
    timestamp: datetime = Field(default_factory=_maintenant)
    acteur: str = Field(default="system", max_length=255)


class Run(SQLModel, table=True):
    __tablename__ = "runs"

    run_id: str = Field(primary_key=True, max_length=255)
    mode: str = Field(max_length=16)
    statut: str = Field(max_length=32)
    demarre_a: datetime = Field(default_factory=_maintenant)
    termine_a: datetime | None = None
    erreur: str | None = Field(default=None, max_length=1024)


class Checkpoint(SQLModel, table=True):
    __tablename__ = "checkpoints"

    id: int | None = Field(default=None, primary_key=True)
    run_id: str = Field(max_length=255, foreign_key="runs.run_id", index=True)
    etape: str = Field(max_length=64)
    payload: dict[str, Any] = Field(default_factory=dict, sa_column=Column(JSON))
    timestamp: datetime = Field(default_factory=_maintenant)


class Rapport(SQLModel, table=True):
    __tablename__ = "rapports"

    run_id: str = Field(primary_key=True, max_length=255, foreign_key="runs.run_id")
    rapport: dict[str, Any] = Field(default_factory=dict, sa_column=Column(JSON))
    timestamp: datetime = Field(default_factory=_maintenant)


class Metrique(SQLModel, table=True):
    __tablename__ = "metriques"

    id: int | None = Field(default=None, primary_key=True)
    run_id: str = Field(max_length=255, foreign_key="runs.run_id", index=True)
    duree_s: float = Field(default=0.0)
    tokens_entree: int = Field(default=0)
    tokens_sortie: int = Field(default=0)
    tokens_cache: int = Field(default=0)
    timestamp: datetime = Field(default_factory=_maintenant)

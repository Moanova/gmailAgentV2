"""TSK11: app schema (7 tables) and seed from the embedded config/*.yaml files.

Runs on SQLite in-memory: schema/metadata checks and seed idempotence need no Postgres.
"""

import unicodedata
from pathlib import Path

import pytest
import yaml
from sqlalchemy import create_engine
from sqlmodel import Session, SQLModel

import db.models  # noqa: F401  (populates metadata)
from db.seed import charger_config, seed_initial

CONFIG = Path(__file__).resolve().parents[4] / "config"
TABLES = {"libelles", "settings", "config_history", "runs", "checkpoints", "rapports", "metriques"}


def test_metadata_contient_les_7_tables() -> None:
    assert TABLES <= set(SQLModel.metadata.tables)


def test_table_runs_colonnes() -> None:
    cols = SQLModel.metadata.tables["runs"].c
    for nom in ("run_id", "mode", "statut", "demarre_a", "termine_a", "erreur"):
        assert nom in cols


def test_fk_checkpoints_vers_runs() -> None:
    fks = SQLModel.metadata.tables["checkpoints"].c["run_id"].foreign_keys
    assert any(str(fk.column) == "runs.run_id" for fk in fks)


def test_config_yaml_valide() -> None:
    cfg = charger_config(CONFIG)
    libelles = cfg["libelles"]
    assert len(libelles) == 7
    for cle, entry in libelles.items():
        assert "." in cle  # clé logique groupe.nom
        libelle = entry["libelle"]
        assert libelle.startswith("Agent/")
        assert len(libelle) <= 225
        assert libelle == unicodedata.normalize("NFC", libelle)
    assert "retention_runs_jours" in cfg["settings"]


@pytest.fixture()
def session() -> Session:
    engine = create_engine("sqlite://")
    SQLModel.metadata.create_all(engine)
    with Session(engine) as s:
        yield s


def test_seed_initial_idempotent(session: Session) -> None:
    seed_initial(session, CONFIG)
    premier = session.exec(SQLModel.metadata.tables["libelles"].select()).all()
    assert len(premier) == 7
    seed_initial(session, CONFIG)
    second = session.exec(SQLModel.metadata.tables["libelles"].select()).all()
    assert len(second) == 7


def test_seed_settings(session: Session) -> None:
    seed_initial(session, CONFIG)
    settings = session.exec(SQLModel.metadata.tables["settings"].select()).all()
    assert any(s.cle == "retention_runs_jours" and s.valeur == "90" for s in settings)

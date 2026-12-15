# TSK11 — Schéma Postgres + seed (fiche)

Passage en **En cours** le 15/12/2026. Dépend de : #TSK02 (En revue).

## Objectif

Tables `libelles`, `settings`, `config_history`, `runs`, `checkpoints`, `rapports`, `metriques` ;
migrations ; seed initial depuis `config/labels.yaml` / `config/settings.yaml` embarqués (D2, D13).

## Sous-tâches

- [x] **Tests d'abord** (TDD) : `packages/py/db/tests/test_app_seed.py` (6 tests, SQLite in-memory)
- [x] `config/labels.yaml` : 7 libellés fournis par l'utilisateur (classification.a-repondre,
  classification.information, classification.notification, suivi.traite, suivi.doublon,
  suivi.valide-spam, suivi.spam-confirme) — préfixe `Agent/`, NFC, ≤ 225 car. (D6)
- [x] `config/settings.yaml` : `retention_runs_jours=90` (purge D14)
- [x] Modèles SQLModel (`db/models/gmailagent.py`) : 7 tables, FK checkpoints/rapports/
  metriques → runs
- [x] Migration alembic `0001_gmailagent_app_tables` (branche `gmailagent`)
- [x] `db/seed.py` : `charger_config` + `seed_initial` idempotent (insert-only)
- [x] 6 tests passés ; suite CI **68 passed** ; pyflakes/compileall OK ; `pyyaml` ajouté à db
- [x] CI/AGENTS.md : cible `packages/py/db/tests/test_app_seed.py` ajoutée
- [x] Kanban TSK11 → En cours ; commit local (push sur instruction)

## Journal

- 15/12/2026 : TDD respecté. Tests PG-only pré-existants du scaffolding (test_db_engine,
  test_db_metrics_pg) exclus des cibles CI (nécessitent une vraie Postgres).

## Historique

- 15/12/2026 : À faire → **En cours**.

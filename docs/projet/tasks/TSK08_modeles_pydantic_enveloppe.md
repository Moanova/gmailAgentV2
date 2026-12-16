# TSK08 — Modèles Pydantic et enveloppe (fiche)

Passage en **En cours** le 15/12/2026. Dépend de : #TSK02 (En revue).

## Objectif

Modèles (`MessageClasse`, `SyntheseEtape`, `RapportFinal`, `ResumeRun`) + enveloppe `meta`
(`run_id`, `etape`, `agent`, `timestamp`) ; sérialisation JSON alimentant checkpoints et rapport.

## Sous-tâches

- [x] Package workspace `packages/py/contracts` (pyproject uv_build, `src/contracts/`, `py.typed`)
- [x] Modèles v2 (`contracts/models.py`) : `Meta`, `MessageLu`, `MessageClasse` (clé logique,
  urgence, `message_id_rfc`, empreinte SHA-256), `SyntheseSpam`, `SyntheseClassification`,
  `SyntheseEtape` (union discriminée par `agent`), `ResumeRun`, `RapportFinal` — sans
  suppression (D2), run_id en str (execution_id Studio)
- [x] Sérialisation JSON (`model_dump(mode="json")` / `model_validate_json`) — contrats
  inter-étapes, checkpoints Postgres, rapport final
- [x] Tests unitaires : 8 tests (round-trip JSON, extra=forbid, patterns empreinte/message-id/
  clé logique, discriminator, timestamp UTC, validateurs ResumeRun) — 8 passed
- [x] `uv.lock` régénéré (membre `contracts` ajouté) ; CI/AGENTS.md : pytest inclut
  `packages/py/contracts/tests` — suite complète 39 passed, pyflakes OK
- [x] Kanban TSK08 → En cours ; commit local (push sur instruction)

## Journal

- 15/12/2026 : forme reprise du dépôt v1 `agent_contracts.py`, adaptée v2 (agents spam +
  classification uniquement, pas de suppression ; run_id str).

## Historique

- 15/12/2026 : À faire → **En cours**.
- 16/12/2026 : **En cours → En revue** (rattrapage kanban : tâche implémentée et testée, en attente de validation utilisateur).

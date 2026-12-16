# TSK24 — Triggers / schedules (fiche)

Passage en **En cours** le 15/12/2026. Dépend de : #TSK18.

## Objectif

Schedule cron Studio du run de tri (remplacement du cron local), politique d'overlap,
déclenchement manuel via UI/API (fait en TSK21/22).

## Sous-tâches

- [x] **Tests d'abord** (TDD) : 2 tests (découverte `run-tri`, délégation activité → orchestrer_run)
- [x] Workflow Temporal `worker/workflows/run_tri.py` : `@workflow.define(name="run-tri")` +
  activité déléguant à `orchestrer_run` (TSK18), input `{mode, run_id?}` (D9)
- [x] 2 tests passés ; suite **111 passed** ; pyflakes OK
- [x] Push + `mistral deploy` OK (tous modules dont agent) ; `run-tri` enregistré (vérifié via API)
- [x] Schedule cron créé via MCP : `0 7 * * *` UTC, input `{mode: "dry-run"}`, overlap=1 (skip),
  id `a3df42f0…`, prochaine exécution 2026-12-16T07:00:00Z
- [x] Fix sandbox Temporal (imports lourds déplacés dans le corps de l'activité)

## Historique

- 15/12/2026 : À faire → **En cours**.
- 16/12/2026 : **En cours → En revue** (rattrapage kanban : tâche implémentée et testée, en attente de validation utilisateur).

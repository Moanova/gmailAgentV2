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
- [ ] Push + `mistral deploy` + vérification enregistrement `run-tri` (en cours)
- [ ] Schedule cron Studio (politique d'overlap) via MCP
- [ ] Fiche à jour ; SESSIONS.md

## Historique

- 15/12/2026 : À faire → **En cours**.

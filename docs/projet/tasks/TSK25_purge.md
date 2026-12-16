# TSK25 — Run de purge planifié (fiche)

Passage en **En cours** le 15/12/2026. Dépend de : #TSK11, #TSK18.

## Objectif

Workflow séparé hebdomadaire : suppression en Postgres des checkpoints/rapports détaillés
des runs terminés de plus de `retention_runs_jours` (setting, défaut 90 j) + historique de
config (`config_history`) au-delà de sa rétention (365 j) ; agrégats conservés (métriques,
lignes `runs`) — D14. Les libellés Gmail et les secrets ne sont jamais purgués par l'app.

## Sous-tâches

- [x] **Tests d'abord** (TDD) : 4 tests dans `apps/worker/tests/test_purge.py`
  (purge des vieux runs terminés en gardant métriques/runs, purge de l'historique de config,
  découverte du workflow `purge`, délégation de l'activité)
- [x] `apps/worker/src/worker/purge.py` : `purger(session, retention_historique_jours=365)`
  — lit `retention_runs_jours` dans `settings`, supprime `Checkpoint`/`Rapport` des runs
  terminés hors rétention et `ConfigHistory` ancien, commit et retourne les compteurs
- [x] `apps/worker/src/worker/workflows/purge.py` : workflow `purge` (sandbox-safe : imports
  lourds dans le corps de l'activité), input `{retention_historique_jours: 365}`
- [x] 4 tests passés ; suite complète **115 passed** ; pyflakes OK
- [x] Push de fin de phase 9 (`3e8c0c0`) + `mistral deploy` OK ; workflow `purge` enregistré
  (vérifié via `list_workflows`)
- [x] Schedule cron créé via MCP : `0 3 * * 0` UTC, input `{retention_historique_jours: 365}`,
  id `45356413…`, **mis en pause** (`paused: true`, prochaine exécution prévue
  2026-12-20T03:00:00Z) sur décision utilisateur — réactiver via `resume_workflow_schedule`.

## Historique

- 15/12/2026 : À faire → **En cours**. Implémentation TDD terminée, tests 115 passed.
  Push `3e8c0c0` + déploiement + schedule `45356413…` créé puis mis en pause.
- 16/12/2026 : **En cours → En revue** (rattrapage kanban : tâche implémentée et testée, en attente de validation utilisateur).

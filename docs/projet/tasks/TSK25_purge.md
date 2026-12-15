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
- [ ] **À faire après le push de fin de phase 9 + redéploiement du worker** : créer le
  schedule cron hebdomadaire via MCP (`create_workflow_schedule`, workflow `purge`,
  déploiement `github-moanova-gmailagentv2-worker`, cron `0 3 * * 0` UTC, input
  `{retention_historique_jours: 365}`) **puis le mettre en pause** (`pause_workflow_schedule`)
  sur décision utilisateur — la purge automatique n'est pas souhaitée pour l'instant.
  Motif du report : le workflow `purge` n'est pas encore enregistré côté Studio
  (`list_workflows` → `run-tri` seul tant que le code n'est pas déployé).

## Historique

- 15/12/2026 : À faire → **En cours**. Implémentation TDD terminée, tests 115 passed.
  Commit **local uniquement** (push de fin de phase 9 sur instruction utilisateur).

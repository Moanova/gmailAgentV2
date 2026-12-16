# TSK18 — Workflow du run de tri (étapes 0–6) (fiche)

Passage en **En cours** le 15/12/2026. Dépend de : #TSK10, #TSK15, #TSK17 (En revue).

## Objectif

Workflow durable : démarrage (run_id = execution_id, checkpoint initial Postgres), étapes 1–2
(spam), 3–4 (classification), 5 (stub, D8), 6 (rapport final + métriques + résumé, checkpoint
final) ; rejets → `echec_technique` journalisé ; input normalisé `{ mode, run_id? }` (D9, D10).

## Sous-tâches

- [x] **Tests d'abord** (TDD) : 3 tests (`test_run_tri.py`, mocks + SQLite StaticPool)
- [x] `apps/worker/src/worker/run_tri.py` : `orchestrer_run(deps, mode, run_id)` — étapes 0–6,
  checkpoints Postgres (démarrage/final), run en table `runs`, rapport en `rapports`, métriques,
  écritures libellés via resolveur + outils (dry-run journalisé, règle E), rejets C1–C6 →
  `echec_technique` + `echec_partiel`
- [x] Protocols injectables (`Outils`, `Appels`, `Resolveur`) pour les TU mockés
- [x] 3 tests passés ; suite **99 passed** ; pyflakes/compileall OK
- [x] Kanban nettoyé (doublons retirés), TSK10/TSK15/TSK17 → En revue, TSK18 → En cours ; commit local

## Journal

- 15/12/2026 : TDD. L'orchestration est une fonction pure testable ; le workflow Temporal
  (mistralai-workflows) l'appellera en activités lors du déploiement (TSK18/TSK20 reprise).

## Historique

- 15/12/2026 : À faire → **En cours**.
- 16/12/2026 : **En cours → En revue** (rattrapage kanban : tâche implémentée et testée, en attente de validation utilisateur).

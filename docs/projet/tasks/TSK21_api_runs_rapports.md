# TSK21 — API runs/rapports + métriques (fiche)

Passage en **En cours** le 15/12/2026. Dépend de : #TSK11, #TSK18.

## Objectif

Endpoints `GET /runs`, `GET /runs/{run_id}/rapport`, `POST /runs` (lancer, `mode`),
`POST /runs/{run_id}/cancel` ; métriques par run persistées dans le rapport (D5, D12).

## Sous-tâches

- [x] **Tests d'abord** (TDD) : 5 tests (`test_runs.py`, SQLite + faux lanceur + faux caller)
- [x] Service `api/runs/service.py` : lister runs, get rapport, lancer run (mode validé
  `dry-run`/`reel`, défaut dry-run D9, run_id = uuid), annuler run (D11) ; Protocol
  `LanceurWorkflow` mockable (branchement workflows en déploiement)
- [x] Routes `api/routers/api/runs/route.py` (groupe `runs`, caller requis, response_model
  typés) : GET /api/runs, GET /api/runs/{id}/rapport, POST /api/runs, POST /api/runs/{id}/cancel
- [x] 5 tests passés ; suite **109 passed** ; pyflakes OK
- [x] Fiche + SESSIONS.md ; commit local

## Historique

- 15/12/2026 : À faire → **En cours**.
- 16/12/2026 : **En cours → En revue** (rattrapage kanban : tâche implémentée et testée, en attente de validation utilisateur).

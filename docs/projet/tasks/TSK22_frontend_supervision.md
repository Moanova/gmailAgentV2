# TSK22 — Frontend supervision des runs (fiche)

Passage en **En cours** le 15/12/2026. Dépend de : #TSK21.

## Objectif

Pages historique des runs + détail (rapport final + résumé), lancement manuel d'un run
(formulaire `mode`), bouton d'interruption (cancel/terminate) (D1, D12).

## Sous-tâches

- [x] **Tests d'abord** (TDD) : 6 tests `apps/web/src/runs/api.test.ts` (bun test, fetch mocké)
- [x] Module client `apps/web/src/runs/api.ts` : listerRuns, getRapport, lancerRun(mode),
  annulerRun — via le gateway `/api`
- [x] Pages tanstack-start : `/runs/` (liste + formulaire de lancement + bouton annuler) et
  `/runs/$runId` (détail : statut global + rapport JSON + bouton annuler)
- [x] 6 tests front passés ; `bun run build` OK ; test root-screens en échec **pré-existant**
  (vérifié sur commit antérieur, hors scope)
- [x] Fiche + SESSIONS.md ; commit local

## Historique

- 15/12/2026 : À faire → **En cours**.
- 16/12/2026 : **En cours → En revue** (rattrapage kanban : tâche implémentée et testée, en attente de validation utilisateur).

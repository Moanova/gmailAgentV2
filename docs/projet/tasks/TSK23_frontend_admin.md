# TSK23 — Frontend page admin (fiche)

Passage en **En cours** le 15/12/2026. Dépend de : #TSK13, #TSK22.

## Objectif

UI admin de configuration : libellés, settings, rétention de purge, migration de libellés (D13).

## Sous-tâches

- [x] **Tests d'abord** (TDD) : 6 tests `apps/web/src/admin/api.test.ts` (fetch mocké)
- [x] Module client `admin/api.ts` : lister/put libelles, migrer, lister/put settings, historique
- [x] Page `routes/admin.tsx` : édition libellés, migration de libellé, settings (dont
  `retention_runs_jours`), historique de configuration
- [x] 12 tests front (admin+runs) passés ; `bun run build` OK ; suite back **109 passed**
- [x] Fiche + SESSIONS.md ; commit + push groupé (instruction utilisateur)

## Historique

- 15/12/2026 : À faire → **En cours**.
- 16/12/2026 : **En cours → En revue** (rattrapage kanban : tâche implémentée et testée, en attente de validation utilisateur).

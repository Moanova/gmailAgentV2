# TSK20 — Interruption propre et reprise (fiche)

Passage en **En cours** le 15/12/2026. Dépend de : #TSK18.

## Objectif

`cancel`/`terminate` exposés (API/UI), reprise après crash (checkpoints Postgres + workflows
durables), continue-as-new si historique borné, tests (D11).

## Sous-tâches

- [x] **Tests d'abord** (TDD) : 2 tests (reprise depuis checkpoint, interruption)
- [x] Reprise : `orchestrer_run` lit le dernier checkpoint du run_id et saute l'étape déjà
  validée (spam non rejoué, D11)
- [x] `interrompre_run(session, run_id, statut)` : cancel/terminate → run marqué annulé
- [x] 2 tests passés ; suite **104 passed** ; pyflakes OK
- [x] Fiche + SESSIONS.md ; commit local puis push groupé (instruction utilisateur)

## Historique

- 15/12/2026 : À faire → **En cours**.
- 16/12/2026 : **En cours → En revue** (rattrapage kanban : tâche implémentée et testée, en attente de validation utilisateur).

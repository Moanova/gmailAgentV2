# TSK19 — Écritures de libellés (étapes 2 et 4) (fiche)

Passage en **En cours** le 15/12/2026. Dépend de : #TSK12, #TSK18.

## Objectif

`label_message` en `mode: reel` ; en dry-run, écritures journalisées seulement (règle E, D9) ;
idempotence par requêtes construites depuis le registre.

## Sous-tâches

- [x] **Tests d'abord** (TDD) : 3 tests (`test_ecritures_libelles.py`)
- [x] Idempotence dans `_ecrire_libelles` (`run_tri.py`) : lecture des `labelIds` actuels via
  `get_message`, seuls les libellés manquants sont écrits (reprise sans doublon, D11)
- [x] `mode: reel` exécute ; dry-run journalise seulement (règle E)
- [x] 3 tests passés ; suite **102 passed** ; pyflakes OK
- [x] Fiche + SESSIONS.md ; commit local (push groupé fin de phase, per instruction)

## Historique

- 15/12/2026 : À faire → **En cours**.
- 16/12/2026 : **En cours → En revue** (rattrapage kanban : tâche implémentée et testée, en attente de validation utilisateur).

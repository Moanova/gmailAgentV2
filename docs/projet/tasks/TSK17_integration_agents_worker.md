# TSK17 — Intégration des agents dans le worker (fiche)

Passage en **En cours** le 15/12/2026. Dépend de : #TSK15, #TSK16 (En revue).

## Objectif

Appels agents depuis le workflow (sessions one-shot par run + cancel en fin de run), retry 3
tentatives backoff exponentiel + jitter (base 2 s) sur 429/5xx ; tests mockés.

## Sous-tâches

- [x] **Tests d'abord** (TDD) : 4 tests (`test_agents_client.py`, `FausseSession`/`FauxServiceAgents`)
- [x] `apps/worker/src/worker/agents_client.py` : `AppelsAgents` (Protocol `ServiceAgents`/
  `SessionAgent` mockables), `executer_synthese()` — session one-shot, `cancel()` en `finally`
  (même en cas d'erreur), retry 3x backoff exponentiel+jitter sur `ErreurTemporaire` (429/5xx),
  parsing `extraire_json` + validation C1–C6 (`valider_synthese`)
- [x] Dépendances worker : `contracts`, `validation` ajoutés (+ sources workspace root)
- [x] 4 tests passés ; suite **96 passed** ; pyflakes OK
- [ ] Déploiement effectif des agents managés (`agents deploy` depuis clone standalone de `agents/`)
- [x] Kanban : TSK15/TSK16 → En revue, TSK17 → En cours ; commit local

## Journal

- 15/12/2026 : TDD. Le sleep du backoff est injectable (testé sans attente réelle).

## Historique

- 15/12/2026 : À faire → **En cours**.

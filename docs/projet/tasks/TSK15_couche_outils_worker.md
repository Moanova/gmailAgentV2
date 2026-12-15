# TSK15 — Couche outils côté worker (fiche)

Passage en **En cours** le 15/12/2026. Dépend de : #TSK14 (En revue).

## Objectif

Allow-list (`search_threads`, `get_thread`, `get_message`, `label_message`, `list_labels`),
substitution de la requête `search_threads` (D54), dry-run journalisé (règle E), plafonds
anti-boucle, cache `list_labels` par run ; tests avec mocks.

## Sous-tâches

- [x] **Tests d'abord** (TDD) : 7 tests avec `FauxConnecteur` (mock)
- [x] `apps/worker/src/worker/tools.py` : `OutilsGmail` (allow-list, requête imposée
  `in:unread`, dry-run journalisé sans exécution, `mode: reel` exécuté, plafond anti-boucle,
  cache `list_labels` par run) + Protocol `ConnecteurGmail`
- [x] 7 tests passés ; suite complète **75 passed** ; pyflakes OK
- [x] Kanban : TSK15 → En cours ; dépendance #TSK15 ajoutée sur TSK12
- [x] Commit local (push sur instruction)

## Journal

- 15/12/2026 : connecteur Gmail déjà authentifié (TSK14) ; couche outils mockée en TU, branchée
  sur le connecteur Studio en production. Note : `get_message` non exposé séparément par le
  connecteur built-in — `get_thread` retourne les messages.

## Historique

- 15/12/2026 : À faire → **En cours**.

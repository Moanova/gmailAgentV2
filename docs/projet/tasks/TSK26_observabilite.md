# TSK26 — Observabilité (fiche)

Passage en **En cours** le 15/12/2026. Dépend de : #TSK21.

## Objectif

Capability `observability` activée, redaction client-side des traces vérifiée (B6), métriques par
run exposées via l'API (D5/D12) ; rétention traces 30 j (natif Studio).

## Sous-tâches

- [x] **Vérification plateforme** : envoi de traces = clé API seule (tout plan) ; lecture Studio
  (Trace Explorer + `/v1/observability/*`) = org **Enterprise** + rôle (Org Admin / Workspace
  Admin / Observability Viewer) — compte pro individuel suffisant pour l'envoi, pas pour la
  lecture live. Conséquence actée : B6 vérifié **côté client** (test), `OBSERVABILITY_READ_ENABLED`
  reste `false`. Rétention 30 j natif confirmée (doc Studio).
- [x] **Test d'abord** (B6) : `tests/test_observability_config.py` — span avec email + bearer
  token exporté via `RedactingSpanExporter` (policy par défaut) → `[REDACTED]`, attributs non
  sensibles intacts. (L'app installe ce wrapper dans `core/tracing.py::configure_tracing`,
  appelé depuis `api/main.py`.)
- [x] **Métriques par run via l'API (D5)** — tests d'abord dans `apps/api/tests/test_runs.py`,
  puis `lister_runs` joint la table `metriques` et `RunOut` gains `metriques:
  {duree_s, tokens_entree, tokens_sortie, tokens_cache} | null`.
- [x] **Durée réelle persistée** — test d'abord dans `test_run_tri.py`, puis `orchestrer_run`
  écrit `Metrique.duree_s = (termine_a - demarre_a)` au lieu de 0.0. Tokens : 0 tant que le
  service agents réel n'expose pas l'`usage` (déploiement agents managés en attente).
- [x] Suite complète **118 passed** ; pyflakes OK (périmètre CI `apps/api/src apps/worker/src`).

## Historique

- 15/12/2026 : À faire → **En cours** → implémentation TDD terminée. Commit **local uniquement**
  (push de fin de phase 9 sur instruction utilisateur).
- 16/12/2026 : **En cours → En revue** (rattrapage kanban : tâche implémentée et testée, en attente de validation utilisateur).

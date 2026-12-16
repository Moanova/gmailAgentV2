# TSK27 — Plan de tests + TU/TI (fiche)

Passage en **En cours** le 15/12/2026. Dépend de : #TSK20.

## Objectif

`tests/plan_tests.md` + critères d'acceptation (`docs/test/acceptation.md`) ; TU/TI rejoués dans
le nouvel environnement (mocks connecteur/agents, dry-run, rejets C1–C6, interruption, purge).

## Sous-tâches

- [x] Rejeu complet de la suite (15/12/2026) : **118 passed** (périmètre CI pytest), 177 passed
  en incluant cli/env/utils/agent ; `pyflakes apps/api/src apps/worker/src` OK ; `bun test` 54/62
  (8 échecs **préexistants** du scaffolding `root-screens`/`setup`, code métier runs+admin
  12/12) ; `bun run build` OK
- [x] `tests/plan_tests.md` : recensement réel par fichier (counts `pytest --collect-only`),
  rattachement TSKnn, matrice de couverture par critère transverse (dry-run/règle E, C1–C6,
  interruption/reprise, purge D14, idempotence, allow-list, redaction B6, métriques D5),
  commandes de qualité + résultats, hors périmètre (recette réelle = TSK28)
- [x] `docs/test/acceptation.md` : adapté de la v1 — critères de sortie par phase 1–10 (plan
  macro v2) + transverses, état de validation au 15/12/2026
- [x] Aucun test manquant révélé par l'audit de couverture

## Historique

- 15/12/2026 : À faire → **En cours** → rédigé. Commit **local** (push uniquement sur
  instruction explicite de l'utilisateur).
- 16/12/2026 : **En cours → En revue** (rattrapage kanban : tâche implémentée et testée, en attente de validation utilisateur).

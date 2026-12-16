# TSK09 — Schémas JSON stricts dynamiques (fiche)

Passage en **En cours** le 15/12/2026. Dépend de : #TSK08 (En cours).

## Objectif

Schémas `strict: true` des agents spam et classification, `enum` construits dynamiquement depuis
le registre de libellés (jamais de nom physique en dur).

## Sous-tâches

- [x] **Tests d'abord** (TDD) : `test_schemas.py` — 6 tests écrits avant le code (rouge à la
  collection, vert après implémentation)
- [x] `contracts/schemas.py` : `schema_agent_strict(agent, cles_registre)` → format
  `json_schema` strict (`strict: true`, `additionalProperties: false`), payload = schéma Pydantic
  du modèle moins `meta`/`agent`, `$defs` non référencés nettoyés ; enums injectés :
  `statut` par agent, `categorie` = clés `classification.*` du registre, `urgence`
  (classification)
- [x] `AgentInconnuError` si agent hors spam/classification
- [x] 14 tests passed (8 TSK08 + 6 TSK09) ; suite complète 45 passed ; pyflakes/compileall OK
- [x] Kanban TSK09 → En cours ; commit local (push sur instruction)

## Journal

- 15/12/2026 : TDD respecté (tests écrits avant `schemas.py`). Pattern de génération repris de
  la v1 (`_schema_payload`, injection d'enums), adapté v2 (2 agents, pas de suppression).

## Historique

- 15/12/2026 : À faire → **En cours**.
- 16/12/2026 : **En cours → En revue** (rattrapage kanban : tâche implémentée et testée, en attente de validation utilisateur).

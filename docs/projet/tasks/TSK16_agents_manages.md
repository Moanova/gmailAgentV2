# TSK16 — Définitions des agents managés (fiche)

Passage en **En cours** le 15/12/2026. Dépend de : #TSK09, #TSK14 (En revue).

## Objectif

Prompts versionnés dans le dépôt + sortie structurée strict + enums dynamiques pour les agents
spam et classification ; `agents deploy` (D4).

## Sous-tâches

- [x] **Tests d'abord** (TDD) : 5 tests (`test_definitions.py`)
- [x] Package `agents-def` : prompts `spam.md`/`classification.md` (repris v1, adaptés v2),
  `lister_agents(config_dir)` → `AgentDef` (prompt rendu avec enums, `response_format` strict
  dict via TSK09, `output_model` Pydantic, allow-list 5 outils)
- [x] Projet agent `agents/` (hors workspace) : `spam.py`, `classification.py` instanciant
  `agents.Agent(model, name, instructions, connectors=[agents.connector("gmail")],
  output_type=...)` — chargement vérifié (`mistralai-agents>=1.1`)
- [x] 5 tests passés ; suite **92 passed** ; pyflakes/compileall OK ; CI cible `agents_def/tests`
- [ ] `agents deploy` effectif des 2 agents managés — reporté à TSK30 (le CLI refuse à la racine
  du dépôt app, qui contient `mistral.json` kind=app ; à lancer depuis le sous-dossier :
  `mistral agents deploy agents/`, monorepo supporté par la doc, aucun second dépôt GitHub)
- [x] Kanban TSK16 → En cours ; commit local

## Journal

- 15/12/2026 : TDD. SDK agents = package séparé `mistralai-agents` ; `output_type=` attend une
  classe Pydantic ; les outils Gmail viennent du `connectors=[agents.connector("gmail")]`, pas
  de `tools=`.

## Historique

- 15/12/2026 : À faire → **En cours**.

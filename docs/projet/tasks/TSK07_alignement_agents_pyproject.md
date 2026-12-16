# TSK07 — Alignement AGENTS.md / pyproject avec D1 (fiche)

Passage en **En cours** le 15/12/2026. Dépend de : #TSK02 (En revue).

## Objectif

Retrait de l'UI Qt du périmètre (décision D1 : frontend web Studio) : `AGENTS.md` aligné,
PySide6 retiré de `pyproject.toml` + `uv.lock` régénéré, tests offscreen Qt retirés ;
résolution du blocage B3. Validation utilisateur requise.

## Sous-tâches

- [x] `pyproject.toml` / `uv.lock` : PySide6 et pywinauto déjà absents (remplacés par le workspace
  app en TSK02 ; groupe dev = pytest/pyflakes/pytest-asyncio) — vérifié
- [x] `AGENTS.md` aligné : §Commandes (`uv sync --locked --all-packages`, `mistral dev`,
  `mistral deploy`, pytest/compileall via `uv run --all-packages`), §Vérifications (plus de Qt
  offscreen), §CI (cibles `apps`/`packages`/`tests`, conforme au workflow)
- [x] `installation/guide-installation-windows11.md` : commandes tests/lint corrigées
- [x] Aucun test Qt offscreen restant (pas de `tests/test_application/`, plus de PySide6)
- [x] B3 levé dans `BLOCKERS.md`
- [ ] Validation utilisateur (passage En revue → Terminé)

## Journal

- 15/12/2026 : grep global — plus aucune référence PySide6/PyQt/pywinauto/Qt/offscreen/src/main
  dans AGENTS.md, README, pyproject.toml, guide Windows 11.

## Historique

- 15/12/2026 : À faire → **En cours**.
- 16/12/2026 : **En cours → En revue** (rattrapage kanban : tâche implémentée et testée, en attente de validation utilisateur).

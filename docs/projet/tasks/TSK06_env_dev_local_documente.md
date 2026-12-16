# TSK06 — Environnement de développement local documenté (fiche)

Passage en **En cours** le 15/12/2026. Dépend de : #TSK02 (En revue), #TSK04 (En revue).

## Objectif

README v2 documentant l'environnement de développement local : §Installation (clone `dev`,
`uv venv`, `uv sync --locked --all-packages`), §Développement local (`mistral dev`, Postgres
locale Docker facultatif, alternative `DATABASE_URL`), §Déploiement (`mistral deploy` par commit
poussé, pas de Docker local requis, secrets dans l'onglet Secrets de l'app Studio).

## Sous-tâches

- [x] README réécrit pour la v2 : prérequis (navigateur, uv, CLI dans WSL2, Docker optionnel),
  installation, dev local (`mistral dev`), déploiement (`mistral deploy`), tests/qualité
  (`uv run --all-packages`), lien guide Windows 11
- [x] Résidus v1 retirés : lancement `src/main.py`, token Gmail local / `init_oauth.py`
  (consentement via connecteur Gmail en phase 4), `QT_QPA_PLATFORM=offscreen`, lint `src`
- [x] Kanban : TSK04/TSK05 → En revue, TSK06 → En cours ; SESSIONS.md ; commit + push

## Journal

- 15/12/2026 : la PR dev→main (#1) a été mergée par l'utilisateur après CI verte (TSK05 fixée).
  README encore en l'état v1 → réécrit pour l'app Studio.

## Historique

- 15/12/2026 : À faire → **En cours**.
- 16/12/2026 : **En cours → En revue** (rattrapage kanban : tâche implémentée et testée, en attente de validation utilisateur).

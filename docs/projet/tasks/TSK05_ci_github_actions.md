# TSK05 — CI GitHub Actions (fiche)

Passage en **En cours** le 15/12/2026. Dépend de : #TSK02 (En revue).

## Objectif

`.github/workflows/ci.yml` fonctionnel sur l'arborescence app (post-scaffolding) : `uv venv` +
`uv sync --no-install-project --locked`, `compileall`, `pyflakes`, `pytest` ; déclenchement
uniquement sur PR `dev` → `main` ; pas de badge README.

## Sous-tâches

- [x] Workflow ajusté à la nouvelle arborescence : `compileall -q apps packages tests`,
  `pyflakes apps/api/src apps/worker/src packages/py`, `pytest tests apps/api/tests apps/worker/tests -q`
- [x] Suppression des résidus v1 : étape apt libs Qt et `QT_QPA_PLATFORM=offscreen` (UI Qt retirée, D1)
- [x] Déclenchement conservé : `pull_request` base `main` + tête `dev` uniquement (décision 01/12)
- [x] Description TSK05 du kanban alignée (PR uniquement, pas de badge, arborescence app)
- [ ] CI verte constatée sur une PR dev → main (à valider à l'ouverture de la PR)

## Journal

- 15/12/2026 : le workflow hérité de la v1 ciblait `src/` (inexistant depuis TSK02) → CI
  nécessairement rouge. Ajusté selon option B validée par l'utilisateur.

## Historique

- 15/12/2026 : À faire → **En cours**.

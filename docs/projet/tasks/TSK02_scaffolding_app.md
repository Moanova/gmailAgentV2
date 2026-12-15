# TSK02 — Scaffolding de l'app (fiche)

Passage en **En cours** le 15/12/2026. Dépend de : #TSK01 (Terminé).

## Objectif

Scaffolder l'app Mistral Studio dans le dépôt avec le preset `app` du Mistral CLI : modules
`apps/web` (tanstack-start), `apps/api` (fastapi), `apps/worker` (workflows), Postgres managed,
capability `observability` ; revue de `mistral.json` ; commit initial de l'app scaffoldée.

## Sous-tâches

- [x] `mistral init --preset app --yes` (dans un répertoire temporaire, le CLI exige un dossier vide ;
  contenu déplacé ensuite à la racine du dépôt)
- [x] `mistral apps capability add workflows` → module `apps/worker` + `deploy/docker/Dockerfile.worker`
- [x] `mistral apps capability add observability` → env vars OTel/Prometheus dans `.env`, glue files
- [x] Revue de `mistral.json` : 4 modules (`api` port 3000 route `/api`, `web` port 3001 route `/`,
  `postgres` managed, `worker` platform workflows) + Dockerfiles `deploy/docker/`
- [x] Fusion des fichiers en conflit avec le dépôt existant :
  - `.gitattributes` : section `.mistral/** linguist-generated` + `export-ignore` conservés
  - `.gitignore` : fusion outillage Python + ignores node/bun/nx
  - `.env.example` : remplacé par le template de l'app (TSK04 fera le nettoyage v2 définitif)
  - `pyproject.toml` / `uv.lock` : remplacés par le workspace uv de l'app (outillage dépôt
    pytest/pyflakes à réintégrer en TSK07 avec l'alignement AGENTS.md)
- [x] Commit initial de l'app scaffoldée sur `dev`

## Journal

- 15/12/2026 : scaffolding exécuté dans `/tmp/scaffold-app` (CLI v0.25.0 exige un dir vide pour
  `--here`) puis déplacé. Le preset `app` ne crée pas le worker par défaut → ajout manuel via
  `capability add workflows`. `observability` ajoutée séparément. `mistral.json` : 4 modules,
  conforme au kanban.

## Historique

- 15/12/2026 : À faire → **En cours**.

# TSK03 — Dockerfiles et premier déploiement (fiche)

Passage en **En cours** le 15/12/2026. Dépend de : #TSK02 (En revue).

## Objectif

Dockerfiles des modules committés (exigés par le CLI), `mistral deploy`, vérification : URL de
l'app répond (page web), API répond, worker enregistré, Postgres créée au premier déploiement.

## Sous-tâches

- [x] Dockerfiles committés (hérités de TSK02) : `deploy/docker/Dockerfile.{api,web,worker}`
- [x] `mistral deploy` depuis le bac à sable (clé API service account en env, contexte TSC | Général)
- [x] Vérification : URL web répond (HTTP 401 auth plateforme = serveur up), API répond (idem,
  logs healthy + Postgres prête), worker enregistré (`ready: true`, 1 worker actif), Postgres créée
- [x] Kanban → En revue, SESSIONS.md

## Journal

- 15/12/2026 : commit TSK02 poussé sur `origin/dev` (`25790b8`, sur autorisation explicite).
  Lancement du déploiement par clé API (`MISTRAL_API_KEY` présente dans le bac à sable).
- 15/12/2026 : **blocage B2** — `mistral deploy` refusé (exit 3) : plan INDIVIDUAL sans Apps.
  B2 réouvert. L'utilisateur active le pay-as-you-go → `api_payg_active: true`.
- 15/12/2026 : 1er déploiement partiel — app créée, web + api OK, **worker en échec** :
  `ImportError: cannot import name 'LoggingHandler' from 'opentelemetry.sdk._logs'`
  (mistralai 3.11.0 incompatible opentelemetry-sdk 1.46.1). Correctif : override
  `opentelemetry-*{api,sdk,exporter-otlp-proto-http,instrumentation-httpx} < 1.46` dans
  `pyproject.toml`, `uv lock` régénéré (otel 1.45.3), commit `2704e40` poussé.
- 15/12/2026 : 2e déploiement **OK** (`ok: true`) — worker, api, web déployés. Worker
  `ready: true`, phase `running`, 1 worker actif. URL app :
  `https://2c9658e2-github-moanova-gmailage-b17053ee-41fe-46cd-b4-ee6cdcc9.apps.mistral.run`.
  Reste : warning `unsetEnv` (MISTRAL_API_KEY, OTEL_METRICS_ENDPOINT, WORKFLOWS_BASE_URL,
  WORKFLOWS_DEPLOYMENT_NAME à définir dans l'onglet Secrets de l'app) → **TSK04**.

## Historique

- 15/12/2026 : À faire → **En cours**.
- 15/12/2026 : **En cours → En revue** (déploiement OK après upgrade pay-as-you-go + fix otel).

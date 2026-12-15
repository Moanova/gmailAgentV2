# TSK04 — Secrets et configuration runtime (fiche)

Passage en **En cours** le 15/12/2026. Dépend de : #TSK03 (En revue).

## Objectif

Secrets workspace (Secrets Manager) + onglet **Secrets de l'app par module** dans Studio
(ex. `MISTRAL_API_KEY`) ; `.env.example` nettoyé pour la v2 (plus de `GOOGLE_*` en local) ;
vérifier que `.env` reste ignoré par git.

## Sous-tâches

- [x] Clé API service account dans le Secrets Manager (fait en TSK01, nom `service_key`)
- [x] Onglet Secrets de l'app `github-moanova-gmailagentv2` (module `api`) :
  - `MISTRAL_API_KEY` → référence `secret:workspace:service_key` (jamais la valeur en clair)
  - `WORKFLOWS_DEPLOYMENT_NAME` → `github-moanova-gmailagentv2-worker`
  - `WORKFLOWS_BASE_URL`, `OTEL_METRICS_ENDPOINT` → **non définies** (fallback sûrs : base URL
    auto, export métriques désactivé ; une valeur bidon aurait des effets de bord)
  - Le lien n'est posé que sur le module `api` (seul à appeler l'API Mistral) — normal.
- [x] `.env.example` : 0 occurrence de `GOOGLE_*` (remplacé par le template app en TSK02 ;
  consentement Gmail délégué au connecteur en phase 4)
- [x] `.env` ignoré par git (`git check-ignore` OK, règle `*.env`) ; aucun `.env` suivi

## Journal

- 15/12/2026 : warning `unsetEnv` du déploiement TSK03 analysé. Valeurs attendues déduites du code
  généré (`packages/py/env/src/env/workflows.py`, `telemetry.py`) et de la doc Mistral :
  `WORKFLOWS_BASE_URL` vide → fallback `SERVER_URL`/`https://api.mistral.ai` ;
  `OTEL_METRICS_ENDPOINT` unset → métriques off ; binding secret = référence
  `secret:workspace:<name>`. Réglages effectués par l'utilisateur dans Studio (module api).

## Historique

- 15/12/2026 : À faire → **En cours**.

# TSK03 — Dockerfiles et premier déploiement (fiche)

Passage en **En cours** le 15/12/2026. Dépend de : #TSK02 (En revue).

## Objectif

Dockerfiles des modules committés (exigés par le CLI), `mistral deploy`, vérification : URL de
l'app répond (page web), API répond, worker enregistré, Postgres créée au premier déploiement.

## Sous-tâches

- [x] Dockerfiles committés (hérités de TSK02) : `deploy/docker/Dockerfile.{api,web,worker}`
- [ ] `mistral deploy` depuis le bac à sable (clé API service account en env, contexte TSC | Général)
- [ ] Vérification : URL web répond, API répond, worker enregistré, Postgres créée
- [ ] Kanban → En revue, SESSIONS.md

## Journal

- 15/12/2026 : commit TSK02 poussé sur `origin/dev` (`25790b8`, sur autorisation explicite).
  Lancement du déploiement par clé API (`MISTRAL_API_KEY` présente dans le bac à sable).
- 15/12/2026 : **blocage** — `mistral deploy` refusé (exit 3, code `auth`) : « Your plan does not
  include Apps. Upgrade to pay-as-you-go ». Plan effectif constaté via MCP `get_usage_limits` :
  **INDIVIDUAL**, `api_payg_active: false`, org TSC / workspace Général, 0 app existante.
  → B2 réouvert dans `BLOCKERS.md`. Action utilisateur : upgrade pay-as-you-go sur
  console.mistral.ai. TSK03 bloquée en attendant.

## Historique

- 15/12/2026 : À faire → **En cours**.

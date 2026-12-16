# TSK30 — Branchement des agents managés spam/classification (fiche)

Bloqueur recette TSK28, créé le 15/12/2026 directement en **En cours**. Dépend de : #TSK16, #TSK17.

## Objectif

Rendre le run `run-tri` exécutable de bout en bout en production : le worker doit appeler les
agents managés `spam` et `classification` (définis dans le projet standalone `agents/`, TSK16)
via des sessions one-shot annulées en fin de run (TSK17).

## Constats au 15/12/2026

- `worker/workflows/run_tri.py::_construire_deps` passe `service=None` à `AppelsAgents` →
  `AttributeError` en prod à l'étape 1 (corrigé pour la méthode `executer`, mais le service
  reste à brancher).
- ~~Les agents `spam`/`classification` du projet `agents/` n'ont pas été déployés~~ **Déployés le
  16/12/2026** : le CLI refuse à la racine du dépôt app (il y détecte `mistral.json` kind=app),
  mais la doc supporte le monorepo — aucun second dépôt GitHub nécessaire. Lancement depuis un
  clone du dépôt avec `mistral.json` masqué localement (non commité), en CWD `agents/` :
  `mistral agents deploy .` (working directory `agents/`). Le sous-projet `agents/` a été rendu
  autonome (build du working directory seul) : `contracts` et `agents_def` déplacés dans `agents/`,
  `config/` embarqué en copie (test de synchro `tests/test_agents_config_sync.py`), Dockerfile
  autonome. Agents live : `spam` = `01a27f4d-df08-7281-8cae-df31ea48076a`,
  `classification` = `01a27f4f-4092-74b0-a483-3739826268bc` (rollout succeeded, running).

## Sous-tâches

- [x] Déployer le projet `agents/` (spam + classification) en agents managés — fait le
  16/12/2026 via `mistral agents deploy .` depuis `agents/` (monorepo, working directory
  `agents/`) ; IDs : spam `01a27f4d-df08-7281-8cae-df31ea48076a`, classification
  `01a27f4f-4092-74b0-a483-3739826268bc`
- [ ] Variables d'env des identifiants d'agents (Secrets/env du worker)
- [ ] **TDD** : tests du `ServiceAgents` de prod (fake client SDK : création session, run,
  cancel ; mapping nom d'agent → agent_id)
- [ ] Implémentation `ServiceAgents` prod dans le worker (sessions one-shot via l'API Agents,
  cancel en `finally` — cf. `agents_client.executer_synthese`)
- [ ] `_construire_deps` branche le vrai service
- [ ] Push + `mistral deploy` + relance du dry-run réel (TSK28)

## Répartition

- **Agent (moi)** : code (TDD), env, commits, push sur instruction, `mistral deploy`, déploiement
  des agents via `mistral agents deploy agents/` (avec ton feu vert, action plateforme).
- **Utilisateur** : feu verts (push, déploiements), et confirmation que le connecteur Gmail
  est bien rattaché aux agents déployés (consentement déjà donné pour l'app).

## Historique

- 16/12/2026 : étape 1 faite — sous-projet `agents/` rendu autonome (contracts + agents_def
  déplacés dedans, config embarquée, Dockerfile autonome, CI/AGENTS.md à jour, 124 tests passed),
  entrypoint `spam:agent` puis `classification:agent`, deux `agents deploy` réussis depuis le
  dépôt (working directory `agents/`, aucun second repo) ; agents `spam` et `classification` live.
- 15/12/2026 : créée en En cours (bloqueur TSK28 constaté en recette).
- 15/12/2026 (fin de séance) : correctif `executer` commité (`0e83cbb`) ; TSK28 déplacée en
  **En revue** à la demande de l'utilisateur (les tâches seront validées en batch quand
  l'app sera testable en conditions réelles). Prochaine séance : déploiement des agents
  `agents/` puis `ServiceAgents` prod, pour débloquer le dry-run réel.

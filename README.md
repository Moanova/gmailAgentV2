# gmailAgent

Version 2 de l'agent personnel de classement de messages Gmail : app hébergée 24/7 sur [Mistral Studio](https://console.mistral.ai) (API FastAPI + worker workflows + frontend web tanstack-start + Postgres managée + agents managés).

Spécification : [docs/design/conception.md](docs/design/conception.md).
workflow : [docs/design/workflow.md](docs/design/workflow.md).
suivi : [docs/projet/kanban.md](docs/projet/kanban.md).

![Licence: AGPL-3.0](https://img.shields.io/badge/Licence-AGPL--3.0-blue.svg)
![Status: In development](https://img.shields.io/badge/Statut-En%20développement-orange)
![Python: 3.14+](https://img.shields.io/badge/Python-3.14+-blue.svg?logo=python)

## Prérequis

- **Navigateur** : Mistral Studio ([console.mistral.ai](https://console.mistral.ai)) et GitHub ; le poste utilisateur n'a besoin que d'un navigateur (le développement effectif se fait dans Vibe Code Web, bac à sable déjà outillé).
- **uv** (outillage du dépôt : environnement virtuel Python épinglé à 3.14 via `.python-version`) : [docs.astral.sh/uv](https://docs.astral.sh/uv/)
- **Mistral CLI** (macOS/Linux, ou **WSL2** sous Windows 11 — pas de build Windows natif) : pour `mistral dev` / `mistral deploy` en local uniquement.
- **Docker Desktop** : optionnel, uniquement pour `mistral dev` (Postgres locale en conteneur). `mistral deploy` ne requiert **pas** Docker local.

Guide détaillé poste Windows 11 (optionnel) : [installation/guide-installation-windows11.md](installation/guide-installation-windows11.md).

## Installation

```bash
git clone https://github.com/Moanova/gmailAgentV2.git
cd gmailAgentV2 && git checkout dev
uv venv                          # crée .venv (interpréteur 3.14 épinglé)
uv sync --locked --all-packages # installe les dépendances verrouillées + les membres du workspace
```

Règles : `uv.lock` est committé, jamais édité à la main — après toute modification de `pyproject.toml`, lancer `uv lock` et **commiter `uv.lock` dans le même commit** (la CI échoue sinon, `--locked`). Ne jamais recréer de `requirements*.txt`. `.env` est ignoré par git.

Sous Windows, les exécutables du venv sont sous `.venv\Scripts\`.

## Développement local

```bash
mistral login        # SSO navigateur (même compte que Studio) — dans WSL2 sous Windows
mistral dev          # démarre Postgres (conteneur Docker), l'API, le worker et le frontend en local
```

- **Docker facultatif** : sans Docker, `mistral dev` démarre sans base locale (alternative : `DATABASE_URL` vers une Postgres externe).
- Le développement effectif se fait dans **Vibe Code Web** : itération privilégiée par commit + push sur `dev` + `mistral deploy` (les Dockerfiles du commit sont buildés sur Mistral Cloud). `mistral dev` en local reste possible pour déboguer.

## Déploiement

```bash
git push origin dev
mistral deploy       # build et déploie le commit poussé sur Mistral Cloud (org/workspace cible
                     # enregistrée dans mistral.json au 1er déploiement)
```

Pas de Docker local requis pour déployer. Les secrets de l'app se règlent dans l'onglet **Secrets** de l'app dans Studio (référence `secret:workspace:<nom>` vers le Secrets Manager) ; la clé API de service account du projet y est stockée (créée en TSK01).

## Guide utilisateur — Studio et l'UI du projet

**L'environnement Mistral Studio.** Le projet est une *app* hébergée dans un workspace Studio (voir `mistral.json` : organisation, workspace, `appId`). Une app regroupe plusieurs **modules** : `api` (FastAPI, servi sur `/api`), `web` (frontend tanstack-start, servi sur `/`), `postgres` (base managée) et `worker` (workflows, déployé à part). Chaque `git push` sur `dev` suivi de `mistral deploy` **rebuild et redéploie** ces modules depuis le commit poussé ; il n'y a rien à installer localement pour utiliser l'app. Dans la console Studio ([console.mistral.ai](https://console.mistral.ai)), la fiche de l'app donne accès aux **builds**, aux **logs** de chaque module, et à l'onglet **Secrets** (les secrets y référencent le Secrets Manager du workspace via `secret:workspace:<nom>` ; la clé de service account du projet en fait partie). L'URL de production de l'app est celle affichée par `mistral deploy`, ex. : `https://<id>-github-moanova-gmailage-<org>.apps.mistral.run`.

**L'UI du projet.** Une fois l'app déployée, ouvrir son URL dans un navigateur :
- `/runs/` — historique des runs (statut, dates, métriques) et bouton pour **lancer un run** (`mode: dry-run` par défaut : aucune écriture dans Gmail, écritures journalisées) ;
- `/runs/<run_id>` — détail d'un run : rapport final, résumé et métriques (durée, tokens) ;
- `/admin` — page d'administration de la configuration (libellés, paramètres, historique).

**Lancer les commandes de tests unitaires** (depuis la racine du dépôt, venv actif — sous WSL2 sur Windows 11) :

```bash
uv run --all-packages --locked python -m pytest tests apps/api/tests apps/worker/tests -q   # tests unitaires Python (mocks, aucun appel réseau)
uv run --all-packages --locked python -m pyflakes apps/api/src apps/worker/src              # lint statique
cd apps/web && bun test && bun run build                                                    # tests + build du frontend
```

La commande CI complète ajoute les packages (`packages/py/*/tests`) et exclut `apps/api/tests/test_metrics.py` (collecteur OTLP local requis) ; elle tourne sur chaque PR `dev` → `main`. Voir [tests/plan_tests.md](tests/plan_tests.md) pour le recensement complet.

## Tests et qualité

```bash
uv run --all-packages --locked python -m compileall -q apps packages tests
uv run --all-packages --locked python -m pyflakes apps/api/src apps/worker/src
uv run --all-packages --locked python -m pytest tests apps/api/tests apps/worker/tests -q
```

La CI GitHub Actions (`.github/workflows/ci.yml`) exécute ces mêmes commandes sur chaque PR
`dev` → `main`.

## Documentation du projet

- [AGENTS.md](AGENTS.md) — méthode de travail, commandes, environnement uv, CI
- [SESSIONS.md](SESSIONS.md) — journal des séances (actions, décisions, blocages)
- [docs/](docs/) — conception, architecture, plan macro, kanban, critères d'acceptation

Branche de travail unique : `dev` (les fusions vers `main` passent par PR avec CI).

## Contenu d'aprentissage

- Déploiement applicatif containerisé sur serveur distant
- Agents gérés
- Utilisation de connecteur MCP et des outils mis à disposition (google)

## Licence

Ce projet est distribué sous licence **AGPL-3.0** — voir [LICENSE](LICENSE) ; copyright (C) 2026 Thomas Soucheleau, voir [NOTICE](NOTICE).
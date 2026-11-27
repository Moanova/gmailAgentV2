# gmailAgent

Version 2 de l'agent personnel de classification des messages gmail.
 - pipeline de tri orchestré en Python (lecture du spam, classification des non lus),
 - avec conversations éphémères Mistral et validation programmatique des synthèses (authenticité des identifiants, complétude, empreintes recalculées).

Spécification : [docs/design/conception.md](docs/design/conception.md).
workflow : [docs/design/workflow.md](docs/design/workflow.md).

![Licence: AGPL-3.0](https://img.shields.io/badge/Licence-AGPL--3.0-blue.svg)
![Status: In development](https://img.shields.io/badge/Statut-En%20développement-orange)
![Python: 3.14+](https://img.shields.io/badge/Python-3.14+-blue.svg?logo=python)

## Prérequis

- [uv](https://docs.astral.sh/uv/) (crée l'environnement virtuel `.venv/` et fournit l'interpréteur Python épinglé dans `.python-version` : 3.14, téléchargé automatiquement au besoin)
- Clé API Mistral dans la variable d'environnement `MISTRAL_API_KEY` (voir `.env.example`)
- Modèle Mistral optionnel via `MISTRAL_MODEL` (défaut : `mistral-large-latest`, ex. `mistral-small-latest`) ; chaque appel est journalisé avec le modèle utilisé dans `logs/gmailagent.log`
- Token Gmail dans `data/gmail_token.json`, généré une seule fois par `python installation/init_oauth.py` (premier flux OAuth, voir tâche T1.7 dans [docs/projet/kanban.md](docs/projet/kanban.md))

## Installation

Depuis la racine du dépôt (branche `dev`) :

```bash
git clone https://github.com/Moanova/gmailAgentV2.git
cd gmailAgentV2 && git checkout dev
uv venv                        # crée .venv avec l'interpréteur épinglé dans .python-version (3.14)
uv sync --no-install-project   # installe les dépendances verrouillées dans uv.lock
```

Windows : mêmes commandes `uv venv` / `uv sync --no-install-project` ; les chemins du venv sont sous `.venv\Scripts\` (ex. `.venv\Scripts\python.exe src\main.py`).

- `uv.lock` est committé et ne se régénère ni ne s'édite à la main : après toute modification de `pyproject.toml`, lancer `uv lock` et commiter `uv.lock` dans le même commit (la CI échoue sinon, `uv sync --locked`).
- Lancer l'application : `.venv/bin/python src/main.py`.
- Lancer les tests : `QT_QPA_PLATFORM=offscreen .venv/bin/python -m pytest tests/ -q`.


## Configuration

A renseigner.

## Usage

A renseigner.

## Tests et qualité

```bash
.venv/bin/python -m py_compile <fichiers modifiés>   # vérification syntaxique
.venv/bin/python -m pyflakes src                        # lint (doit rester clean)
QT_QPA_PLATFORM=offscreen .venv/bin/python -m pytest tests/ -q
```

## Convention d'en-tête des scripts

A renseigner.

## Documentation du projet

- [AGENTS.md](AGENTS.md) — méthode de travail, commandes, environnement uv
- [SESSIONS.md](SESSIONS.md) — journal des séances (actions, décisions, blocages)

Branche de travail unique : `dev`.

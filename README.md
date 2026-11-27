# gmailAgent

Version 2 de l'agent personnel de classification des messages gmail.
 - pipeline de tri orchestré en Python (lecture du spam, classification des non lus),
 - avec conversations éphémères Mistral et validation programmatique des synthèses (authenticité des identifiants, complétude, empreintes recalculées).

Spécification : [docs/design/conception.md](docs/design/conception.md).
workflow : [docs/design/workflow.md](docs/design/workflow.md).

![Licence: AGPL-3.0](https://img.shields.io/badge/Licence-AGPL--3.0-blue.svg)
![Status: In development](https://img.shields.io/badge/Statut-En%20développement-orange)
![Python: 3.10+](https://img.shields.io/badge/Python-3.10+-blue.svg?logo=python)

## Prérequis

- Python ≥ 3.11
- Clé API Mistral dans la variable d'environnement `MISTRAL_API_KEY` (voir `.env.example`)
- Modèle Mistral optionnel via `MISTRAL_MODEL` (défaut : `mistral-large-latest`, ex. `mistral-small-latest`) ; chaque appel est journalisé avec le modèle utilisé dans `logs/gmailagent.log`
- Token Gmail dans `data/gmail_token.json`, généré une seule fois par `python installation/init_oauth.py` (premier flux OAuth, voir tâche T1.7 dans [docs/projet/kanban.md](docs/projet/kanban.md))

## Installation

```bash
python -m venv .venv
.venv/bin/pip install -e ".[dev]"    # Windows : .venv\Scripts\pip.exe ...
```

La commande `gmailagent` est alors disponible (point d'entrée `gmailagent.cli:main` ; équivalent : `python -m gmailagent`).


## Configuration

A renseigner.

## Usage

A renseigner.

## Tests et qualité

A renseigner.

## Convention d'en-tête des scripts

A renseigner.

## Documentation du projet

A renseigner.

Branche de travail unique : `dev`.

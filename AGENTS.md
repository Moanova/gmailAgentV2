# AGENTS.md — gmailAgent

Règles de travail pour tout agent IA intervenant sur ce dépôt.

## Vue d'ensemble

gmailAgent est un agent personnel de tri des messages reçus sur un compte gmail :
- Etablissement de la liste des messages non lus,
- Classification des messages,
- Synthèse des messages traités.


## Documentation de contexte

Au début de chaque séance de travail, recharger dans le contexte (sans que cela dispense de relire la section ciblée au moment d'une modification) :
1. docs/design/conception.md : schéma de conception du pipeline (agents, contrats, doublons, rate limits).
2. docs/design/workflow.md : workflow général (schéma Mermaid, phases agentiques et programmatiques).
3. docs/projet/plan-macro.md : plan macro (10 phases de développement).
4. docs/architecture/ : `validation.md` (contrats canoniques), `agents.md` (contrats d'agents), `gmail.md` (client Gmail, libellés, dry-run).
5. tests/plan_tests.md : plan de tests associés aux tâches.
6. docs/test/acceptation.md : critères d'acceptation des réalisations.
7. SESSIONS.md : actions, décisions et blocages des séances (index ; historique archivé dans `docs/sessions-archive.md`).
8. docs/projet/kanban.md : tableau des tâches.


## Suivi de projet

- L'avancement est suivi dans `docs/projet/kanban.md` (tâches TSKnn, dépendances `→ #TSKnn` déclarées uniquement sur la tâche dépendante).
- `docs/projet/kanban.md` est la source unique de vérité.
- Format du kanban et règles de mise à jour (colonnes en id+nom uniquement, résumés en « Description des tâches », historique et date de passage en Done consignés uniquement dans la fiche) : section « Structure du kanban » de `docs/projet/kanban.md`.
- Le détail d'une tâche TSKnn (analyse, décisions, journal) est consigné dans `docs/projet/tasks/TSKnn_*.md`, créé au passage en Doing.
- Une tâche ne passe en Doing que si ses dépendances sont en Review ou en Done.


## Commandes

- Mettre en place l'environnement (une fois, depuis la racine du dépôt) : `uv venv` puis `uv sync --locked --all-packages` — installe tout ce qui est verrouillé dans `uv.lock`, y compris les membres du workspace (`apps/api`, `apps/worker`, `packages/py/*`) (voir README §Installation pour la procédure complète, y compris pour un tiers).
- Développer en local : `mistral dev` (Postgres locale en conteneur Docker, facultatif ; sans Docker, démarrage sans BDD locale ou via `DATABASE_URL` vers une Postgres externe).
- Déployer : `mistral deploy` (build et déploie le commit poussé sur `dev` ; pas de Docker local requis).
- Lancer les tests : `uv run --all-packages --locked python -m pytest tests apps/api/tests apps/worker/tests agents/contracts/tests packages/py/validation/tests packages/py/db/tests/test_app_seed.py packages/py/labels/tests agents/agents_def/tests -q`.
- Vérifier la syntaxe : `uv run --all-packages --locked python -m compileall -q apps packages agents tests`.


## Environnement reproductible (uv)

- Environnement de référence : venv uv `.venv/` (git-ignoré), créé par `uv venv` avec l'interpréteur épinglé dans `.python-version` (3.14) et les dépendances verrouillées dans `uv.lock` (commité) — identique pour tout le monde.
- Nouvelle dépendance : l'ajouter dans `pyproject.toml` (`[project.dependencies]` pour le runtime, `[dependency-groups] dev` pour les outils de test/lint), puis `uv lock`, et **commiter `uv.lock` dans le même commit** (la CI échoue sinon, `--locked`). Ne jamais recréer de `requirements*.txt` ni éditer `uv.lock` à la main.
- `.pytest_cache/` est git-ignoré.


## Méthode de travail (types de séances)

Règle générale : toute action qui met à jour la base de code (séance d'implémentation ou non) peut être **commitée localement**, mais seuls les **push** (directement sur `dev`, sans PR) et les **PR** (passage `dev` → `main`, avec CI) sont effectués sur **instruction explicite** de l'utilisateur. Le merge de la PR reste à la charge de l'utilisateur.

### Conception / re-conception
- Échange conversationnel : analyse, propositions, décisions actées.
- Livrables : notes de conception dans `docs/design/` ou `docs/architecture/` et mises à jour des specs `docs/specification/` si décision actée ; tâche créée dans `docs/projet/kanban.md` si besoin.

### Implémentation
- 1/ Établir le plan d'implémentation avec l'utilisateur ; 2/ implémenter les tests de la tâche sélectionnée ; 3/ implémenter la tâche sélectionnée ; 4/ exécuter les tests de validation.
- Tout se fait sur la branche `dev`. Si la boucle implémentation/test dépasse 3 itérations sans satisfaire 100 % des tests : arrêter et établir l'état des lieux pour décision utilisateur. En cas d'ambiguïté, demander les compléments nécessaires.
- Livrables : code + tests + docstrings, fiche `docs/projet/tasks/TSKnn_*.md`, kanban (Doing → Review après implémentation + tests, → Done après validation utilisateur).

### Validation
- Exécution des tests et revue des tâches en Review ; retours de l'utilisateur.
- Livrables : résultats des tests consignés, kanban (Review → Done), correctifs éventuels.

### Explication / appropriation de la base de code
- Réponses et explications pour le concepteur (celui qui veut s'approprier la base de code) : architecture, flux, patterns.
- Livrable : aucun fichier modifié.

### Re-documentation
- Mise à jour de la documentation existante (`README.md`, `AGENTS.md`, `docs/`, `SESSIONS.md`) et création de nouveaux documents si nécessaire (ex. rétro-spécification technique).
- Livrables : documents mis à jour ou créés.

### Fin de séance (tous types)
- `SESSIONS.md` renseigné : contenu des travaux, problèmes rencontrés, choix actés.
- Tout blocage non résolu en séance est consigné dans `BLOCKERS.md` (créé à la racine si absent).


## Conventions

- Aucune valeur codée en dur : passer par un fichier de configuration ou une constante de classe.
- Docstrings et commentaires de code : anglais. Messages de commit : anglais, préfixés par la date (ex. `2026-10-10 : ...`).
- Diff minimal : ne pas modifier ce qui n'est pas demandé ; retirer complètement le code mort (pas de `_unused`, pas de shims de compatibilité).


## Vérifications attendues après chaque modification

1. `uv run --all-packages --locked python -m compileall -q apps packages agents tests`.
2. `uv run --all-packages --locked python -m pyflakes apps/api/src apps/worker/src` (doit rester clean ; vérifié aussi en CI).
3. Suite de tests complète (commande ci-dessus).
4. Ne pas lancer l'application en tâche de fond pour tester.

## CI (GitHub Actions)

- Workflow : `.github/workflows/ci.yml`, déclenché uniquement sur `pull_request` de `dev` vers `main` (branche de base `main`, tête `dev` ; types `opened`/`synchronize`/`reopened`) — ni sur `push`, ni de lancement manuel (`workflow_dispatch`).
- Étapes : `uv sync --locked --all-packages` (échoue si `uv.lock` est périmé : régénérer le lock avec `uv lock` à chaque changement de `pyproject.toml`), `compileall -q apps packages agents tests`, `pyflakes apps/api/src apps/worker/src`, `uv run --all-packages --locked --no-sync python -m pytest tests apps/api/tests apps/worker/tests agents/contracts/tests packages/py/validation/tests packages/py/db/tests/test_app_seed.py packages/py/labels/tests agents/agents_def/tests -q --ignore=apps/api/tests/test_metrics.py`.
- Le lint porte sur les sources applicatives (`apps/api/src`, `apps/worker/src`) uniquement ; le code généré des capabilities (`packages/py`) est hors scope.

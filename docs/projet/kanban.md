# Projet gmailAgentV2

Ce document suit l'avancement des tâches de l'implémentation de **gmailAgent v2** (app hébergée
sur Mistral Studio, voir [plan-macro.md](plan-macro.md)). Il est organisé en **5 colonnes** :
- **À faire** : tâches non commencées.
- **En cours** : tâches en cours d'implémentation.
- **En revue** : tâches implémentées + testées, en attente de validation utilisateur.
- **Terminé** : tâches validées par l'utilisateur.
- **Annulé** : tâches abandonnées.

## Structure du kanban

- **Tableau** : colonnes en id uniquement — chaque cellule ne contient que l'identifiant
  (`TSKnn`) ; le nom et le résumé de la tâche figurent en « Description des tâches » ci-dessous.
- **Description des tâches** : entrées triées par ordre numérique d'identifiant ; chaque entrée =
  id, nom, résumé, et dépendances déclarées **uniquement sur la tâche dépendante**
  (`Dépend de : #TSKnn`).
- **Fiche de tâche** : le détail (analyse, décisions, journal, historique et date de passage en
  Terminé) est consigné **uniquement** dans `docs/projet/tasks/TSKnn_*.md`, créée au passage en
  En cours.
- Une tâche ne passe en **En cours** que si ses dépendances sont en **En revue** ou **Terminé**.
- **Terminé** = validée par l'utilisateur (tests exécutés + revue).

---

# Tableau du kanban

## À faire
TSK31

## En cours
TSK30

## En revue
TSK02
TSK03
TSK04
TSK05
TSK06
TSK07
TSK08
TSK09
TSK10
TSK11
TSK12
TSK13
TSK14
TSK15
TSK16
TSK17
TSK18
TSK19
TSK20
TSK21
TSK22
TSK23
TSK24
TSK25
TSK26
TSK27
TSK28
TSK29

## Terminé
TSK01

## Annulé

---

# Description des tâches

Les identifiants TSKnn renvoient aux phases du [plan macro](plan-macro.md) : TSK01–TSK07 =
phase 1, TSK08–TSK10 = phase 2, TSK11–TSK13 = phase 3, TSK14–TSK15 = phase 4, TSK16–TSK17 =
phase 5, TSK18–TSK20 = phase 6, TSK21 = phase 7, TSK22–TSK23 = phase 8, TSK24–TSK26 = phase 9,
TSK27–TSK30 = phase 10.

## TSK01 — Phase 1 : Pré-requis compte et outillage
Vérifier le plan incluant les Apps et l'organisation/workspace Studio (rôles : Workspace Admin
pour les secrets) ; installer le **Mistral CLI** (+ bun, git) — le CLI est macOS/Linux uniquement
(doc officielle), donc sur Windows 11 l'installer dans **WSL2**
(`curl -fsSL https://mistral.ai/cli/install.sh | bash`, bun via `MISTRAL_INSTALL_BUN=1`) ;
`mistral login` (SSO
navigateur, même compte que l'UI Studio ; contexte par défaut OK) ; créer une clé API de
**service account** (recommandé par la gouvernance) pour les workloads, stockée dans le Secrets
Manager (expiration/rotation différées possibles ; valeur jamais copiée hors Secrets Manager).
**Docker non obligatoire** (voir TSK06).
**Environnement de développement = Vibe Code Web (bac à sable agent), pas le poste utilisateur** :
le bac à sable embarque déjà Mistral CLI v0.18.1, bun 1.4.0, git, uv, Docker 26, et un accès
Studio direct via les outils MCP (`mistral_mcp_*`). Le CLI du bac à sable n'est pas en SSO
(`mistral login` = navigateur) : le déploiement s'y fait **par clé API** (clé service account,
jamais affichée). Le poste utilisateur (Windows 11) n'a besoin que d'un **navigateur** (UI
Studio, GitHub, consentement du connecteur Gmail) — git local optionnel pour revue.
Confirmé le 30/11/2026 : compte pro personnel (Apps, agents managés, Secrets Manager OK), 1 org +
workspace par défaut, rôles admin+développeur, clé service account créée et dans le Secrets
Manager. **Sous-tâche incluse** : guide d'installation Windows 11 pour poste optionnel
(`installation/guide-installation-windows11.md`, livré le 30/11/2026) — le développement effectif
se fait dans Vibe Code Web, le poste utilisateur n'a besoin que d'un navigateur. Fiche :
`docs/projet/tasks/TSK01_prerequis_compte_outillage.md`.
Dépend de : —

## TSK02 — Phase 1 : Scaffolding de l'app
`mistral init --preset app` dans le dépôt : modules `apps/web` (tanstack-start), `apps/api`
(fastapi), `apps/worker` (workflows), Postgres, capability `observability` ; revue de
`mistral.json` ; commit initial de l'app scaffoldée.
Dépend de : #TSK01

## TSK03 — Phase 1 : Dockerfiles et premier déploiement
Dockerfiles des modules committés (exigés par le CLI), `mistral deploy`, vérification : URL de
l'app répond (page web), API répond, worker enregistré, Postgres créée au premier déploiement.
Dépend de : #TSK02

## TSK04 — Phase 1 : Secrets et configuration runtime
Secrets workspace (Secrets Manager) + onglet **Secrets de l'app par module** dans Studio
(ex. `MISTRAL_API_KEY`) ; `.env.example` nettoyé pour la v2 (plus de `GOOGLE_*` en local —
consentement délégué au connecteur Gmail) ; vérifier que `.env` reste ignoré par git.
Dépend de : #TSK03

## TSK05 — Phase 1 : CI GitHub Actions
`.github/workflows/ci.yml` : `uv venv` + `uv sync --no-install-project --locked`, `compileall -q`,
`pyflakes`, `pytest` sur l'arborescence app (`apps/`, `packages/`, `tests/`) ; déclenchement
**uniquement** sur PR de `dev` vers `main` (ni push, ni `workflow_dispatch`) ; pas de badge README.
Dépend de : #TSK02

## TSK06 — Phase 1 : Environnement de développement local documenté
`mistral dev` (Postgres locale en conteneur Docker, `.env` local non committé), README
§Installation / §Développement local / §Déploiement (clone `dev`, `uv venv`,
`uv sync --no-install-project`, `mistral login`, `mistral dev`, `mistral deploy`).
**Docker facultatif** : sans Docker, `mistral dev` démarre sans BDD locale (alternative :
`DATABASE_URL` vers une Postgres externe) ; `mistral deploy` ne requiert **pas** Docker local
(build des Dockerfiles du commit poussé sur Mistral Cloud). Le développement se faisant dans
Vibe Code Web (bac à sable outillé : CLI/bun/git/uv/Docker présents), `mistral dev` local y est
optionnel — itération privilégiée par commit+push+`mistral deploy` (les Dockerfiles du commit
sont buildés sur Mistral Cloud). Le poste utilisateur n'a besoin d'aucun outil local.
Dépend de : #TSK02, #TSK04

## TSK07 — Phase 1 : Alignement AGENTS.md / pyproject avec D1
Retrait de l'UI Qt du périmètre (décision D1) : commandes AGENTS.md (plus de
`.venv/bin/python src/main.py`), PySide6 retiré de `pyproject.toml` + `uv lock` régénéré et
committé, tests offscreen Qt retirés ; résolution du blocage B3. Validation utilisateur requise.
Dépend de : #TSK02

## TSK08 — Phase 2 : Modèles Pydantic et enveloppe
Modèles (`MessageClasse`, `SyntheseEtape`, `RapportFinal`, `ResumeRun`) + enveloppe `meta`
(`run_id`, `etape`, `agent`, `timestamp`) ; sérialisation JSON alimentant checkpoints et rapport.
Dépend de : #TSK02

## TSK09 — Phase 2 : Schémas JSON stricts dynamiques
Schémas `strict: true` des agents spam et classification, `enum` construits dynamiquement depuis
le registre de libellés (jamais de nom physique en dur).
Dépend de : #TSK08

## TSK10 — Phase 2 : Validation C1–C6 + empreintes + TU
`collecter_ids_reels`, `valider_synthese` (C1–C6 selon
[validation.md](../architecture/validation.md)), `extraire_json`, normalisation NFC + empreintes
SHA-256, recalcul C6 depuis lecture réelle ; tests unitaires.
Dépend de : #TSK08, #TSK09

## TSK11 — Phase 3 : Schéma Postgres + seed
Tables `libelles`, `settings`, `config_history`, `runs`, `checkpoints`, `rapports`, `metriques` ;
migrations ; seed initial depuis `config/labels.yaml` / `config/settings.yaml` embarqués (D2, D13).
Dépend de : #TSK02

## TSK12 — Phase 3 : Résolution runtime des libellés
Clé logique → `labelId` via `list_labels` (cache par run, création si absent), normalisation NFC
à la lecture (D6).
Dépend de : #TSK11, #TSK14, #TSK15

## TSK13 — Phase 3 : API/UI admin de configuration
Édition des libellés et settings avec historique (`config_history`), endpoint de migration de
libellés (équivalent `migrate-labels` v1), rétention de purge paramétrable (D13, D14) ; protégé
par l'auth plateforme.
Dépend de : #TSK11, #TSK12

## TSK14 — Phase 4 : Connecteur Gmail
Enregistrement du connecteur Gmail dans Studio (consentement délégué au connecteur), secrets
restants dans le Secrets Manager.
Dépend de : #TSK02

## TSK15 — Phase 4 : Couche outils côté worker
Allow-list (`search_threads`, `get_thread`, `get_message`, `label_message`, `list_labels`),
substitution de la requête `search_threads` (D54), dry-run journalisé (règle E), plafonds
anti-boucle, cache `list_labels` par run ; tests avec mocks.
Dépend de : #TSK14

## TSK16 — Phase 5 : Définitions des agents managés
Prompts versionnés dans le dépôt + sortie structurée strict + enums dynamiques pour les agents
spam et classification ; `agents deploy` (D4).
Dépend de : #TSK09, #TSK14

## TSK17 — Phase 5 : Intégration des agents dans le worker
Appels agents depuis le workflow (sessions one-shot par run + cancel en fin de run), retry 3
tentatives backoff exponentiel + jitter (base 2 s) sur 429/5xx ; tests mockés.
Dépend de : #TSK15, #TSK16

## TSK18 — Phase 6 : Workflow du run de tri (étapes 0–6)
Workflow durable : démarrage (run_id = `execution_id`, checkpoint initial Postgres), étapes 1–2
(spam), 3–4 (classification), 5 (stub, hors périmètre D8), 6 (rapport final + métriques + résumé,
checkpoint final) ; rejets → `echec_technique` journalisé ; input normalisé `{ mode, run_id? }`
(D9, D10).
Dépend de : #TSK10, #TSK15, #TSK17

## TSK19 — Phase 6 : Écritures de libellés (étapes 2 et 4)
`label_message` en `mode: reel` ; en dry-run, écritures journalisées seulement (règle E, D9) ;
idempotence par requêtes construites depuis le registre.
Dépend de : #TSK12, #TSK18

## TSK20 — Phase 6 : Interruption propre et reprise
`cancel`/`terminate` exposés (API/UI), reprise après crash (checkpoints Postgres + workflows
durables), continue-as-new si historique borné, tests (D11).
Dépend de : #TSK18

## TSK21 — Phase 7 : API runs/rapports + métriques
Endpoints `GET /runs`, `GET /runs/{run_id}/rapport`, `POST /runs` (lancer, `mode`),
`POST /runs/{run_id}/cancel` ; métriques par run (dates, durées, tokens entrée/sortie/cache lus
depuis les `usage`) persistées dans le rapport (D5, D12).
Dépend de : #TSK11, #TSK18

## TSK22 — Phase 8 : Frontend — supervision des runs
Pages historique des runs + détail (rapport final + résumé), lancement manuel d'un run
(formulaire `mode`), bouton d'interruption (cancel/terminate) (D1, D12).
Dépend de : #TSK21

## TSK23 — Phase 8 : Frontend — page admin
UI admin de configuration : libellés, settings, rétention de purge, migration de libellés (D13).
Dépend de : #TSK13, #TSK22

## TSK24 — Phase 9 : Triggers / schedules
Schedule cron Studio du run de tri (remplacement du cron local), politique d'overlap, déclenchement
manuel via UI/API.
Dépend de : #TSK18

## TSK25 — Phase 9 : Run de purge planifié
Workflow séparé hebdomadaire : suppression en Postgres des checkpoints/rapports détaillés des
runs terminés de plus de `retention_runs_jours` + historique de config au-delà ; agrégats
conservés (D14).
Dépend de : #TSK11, #TSK18

## TSK26 — Phase 9 : Observabilité
Capability `observability` activée, redaction client-side des traces vérifiée (B6), métriques par
run exposées via l'API (D5) ; rétention traces 30 j (natif).
Dépend de : #TSK21

## TSK27 — Phase 10 : Plan de tests + TU/TI
`tests/plan_tests.md` + critères d'acceptation (`docs/test/acceptation.md`) ; TU/TI rejoués dans le
nouvel environnement (mocks connecteur/agents, dry-run, rejets C1–C6, interruption, purge).
Dépend de : #TSK20

## TSK28 — Phase 10 : Recette en conditions réelles
Dry-run réel d'abord, puis petit périmètre réel (`mode: reel` sur quelques messages) — règle E ;
validation utilisateur (passage en Terminé).
Dépend de : #TSK24, #TSK26, #TSK27

## TSK29 — Phase 10 : Guide utilisateur minimal (README)
Quelques paragraphes dans le README : fonctionnement de l'environnement Mistral Studio (app
déployée, modules, Secrets), utilisation de l'UI du projet (pages `/runs`, détail d'un run,
`/admin`), et lancement des commandes de tests unitaires (pytest, pyflakes, bun test).
Dépend de : aucune

## TSK30 — Phase 10 : Branchement des agents managés spam/classification (bloqueur recette TSK28)
Déployer les agents managés `spam`/`classification` (sous-projet `agents/` du dépôt, déployé avec
`mistral agents deploy agents/` — monorepo supporté, aucun second dépôt GitHub) et implémenter le
`ServiceAgents` de production du worker (sessions one-shot vers les agents déployés, cancel en fin
de run, TDD), avec les identifiants des agents en variable d'env. Débloque le dry-run réel.
Dépend de : #TSK16, #TSK17

## TSK31 — Phase 8 : Frontend — rafraîchissement automatique de la supervision des runs
Rafraîchissement périodique (polling) des pages `/runs/` et `/runs/<id>` tant qu'un run affiché est
`en_cours` (ex. `refetchInterval` tanstack-query conditionnel au statut), afin que le statut et le
rapport final apparaissent sans recharger manuellement la page ; arrêt du polling dès que tous les
runs affichés sont terminés. Aucun push (websocket/SSE) : le worker n'est pas joignable en HTTP,
l'UI lit l'état via l'API (`GET /api/runs…`, état persisté dans Postgres par le worker).
Dépend de : #TSK22

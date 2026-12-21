# SESSIONS.md — Journal des séances

Journal des **actions, décisions et blocages** par séance. Utilisé pour la reprise de contexte (voir AGENTS.md, §1).


---

## Séance du 27/11/2026

### Contexte

Première séance sur gmailAgentV2 : initialisation de AGENTS.md & README.md et des pré-requis du projet (environnement uv).

### Actions réalisées

- `.python-version` créé (3.14, conforme à AGENTS.md) ; `pyproject.toml` initialisé (projet virtuel uv, sans build-system : lancement par `.venv/bin/python src/main.py`) avec dépendances runtime (mistralai, google-auth, google-auth-oauthlib, google-api-python-client, PySide6) et groupe dev (pytest, pyflakes, pywinauto sur win32) ; `uv.lock` généré par `uv lock` (59 paquets) puis environnement généré : `uv venv` (CPython 3.14.5 téléchargé automatiquement) + `uv sync --no-install-project --locked`.
- `.env.example` ajouté (template repris de gmailAgent v1 : MISTRAL_API_KEY, MISTRAL_MODEL, GOOGLE_CLIENT_ID/SECRET, LOG_LEVEL, LOG_FILE).
- README.md : badge et prérequis alignés sur Python 3.14 via uv ; section Installation réécrite en procédure uv (clone dev, `uv venv`, `uv sync --no-install-project`, règle du `uv lock` committé) ; sections Tests et qualité / Documentation du projet renseignées. AGENTS.md laissé tel quel (déjà initialisé et cohérent).
- Vérifications : `.venv/bin/python --version` (3.14.5), `pytest --version` (9.2.0), `pyflakes --version` (4.1.0), imports mistralai 3.9.0 / google-api-python-client 2.202.0 / PySide6 6.12.0 OK ; `uv sync --locked` passe (uv.lock frais).

### Décisions clés

| # | Décision | Justification |
| --- | --- | --- |
| D1 | Environnement 100 % uv : `.python-version` = 3.14, `uv venv` + `uv sync --no-install-project`, `uv.lock` committé | Conforme à AGENTS.md §Environnement reproductible ; reproductible pour tout le monde et en CI (`--locked`) |
| D2 | pyproject.toml en projet virtuel (pas de build-system, pas de console script) | AGENTS.md prévoit le lancement par `.venv/bin/python src/main.py`, pas d'installation du package |
| D3 | Liaison Qt choisie : PySide6 (>=6.8) | AGENTS.md impose une UI Qt ; PySide6 (LGPL) est compatible avec la licence AGPL-3.0 du dépôt (PyQt6 est GPL/commercial) |
| D4 | Groupe dev = pytest + pyflakes (+ pywinauto, marqueur win32) | AGENTS.md/CI : tests pytest offscreen et lint pyflakes sur `src/` ; pywinauto limité à Windows pour ne pas casser `uv sync` sur Linux |
| D5 | `.env.example` repris tel quel de gmailAgent v1 | README v2 référence déjà `.env.example`, `MISTRAL_API_KEY` et `installation/init_oauth.py` |

### Blocages

Aucun. Note environnement sandbox : `libGL.so.1` absent (pas de droits root pour apt) → import PySide6.QtWidgets indisponible dans le bac à sable uniquement ; la CI installe les libs Qt système via apt (AGENTS.md §CI) et les tests Qt offscreen se skippent proprement sinon.

### État en fin de séance

Pré-requis en place, committés sur `dev` et poussés sur `origin/dev` (`d0b508d`, push direct sans PR, sur demande explicite de l'utilisateur). Reste à initialiser : `src/`, `tests/`, `docs/`, `.github/workflows/ci.yml` (décrits dans AGENTS.md, phases suivantes).

---

## Séance du 27/11/2026 (2) — conception v2

### Contexte

Base de conception retenue par l'utilisateur : `docs/design/conception-studio-apps.md` du dépôt v1 `gmailAgent` (D63 v1). La partie suppression des messages (transfert `TRASH` T+24h, D47 v1) est retirée du périmètre v2.

### Actions réalisées

- `docs/design/conception.md` rédigé : v2 = pipeline de tri hébergé 24/7 sur Mistral Studio (Apps : API Python + Postgres + agents + workflows, déploiement par commit via Mistral CLI, triggers/webhooks, connecteur Gmail, Secrets Manager, tracing) + UI Qt locale de supervision ; run de tri unique à 2 agents (spam, classification), étapes 1–6 ; invariants C1–C6, dry-run (règle E), allow-list d'outils, périmètre de requête imposé (D54 v1) re-portés ; **aucune suppression** (plus de `TRASH`, plus de run T+24h). Mention explicite : la note pourra être revue/amendée en phase 1 du plan macro ; points ouverts listés (dédoublonnage étape 5, périmètre UI locale, dépendances).
- `docs/design/workflow.md` rédigé : schéma Mermaid du run de tri avec phases agentiques (bleu) / programmatiques (vert) et les trois environnements — Mistral Studio (orchestration, agents, validations, Postgres), serveur Gmail via connecteur (lectures + écritures de libellés uniquement), environnement local (UI Qt de supervision, aucune écriture Gmail directe) — plus mécanismes transverses (reprise, retry, anti-boucle, dry-run, périmètre de requête).

### Décisions clés

| # | Décision | Justification |
| --- | --- | --- |
| D1 | Base de conception v2 = `conception-studio-apps.md` du dépôt v1 (D63 v1) | Instruction explicite de l'utilisateur ; document conservé à cet effet en v1 |
| D2 | Suppression des messages (TRASH T+24h) hors périmètre v2 | Instruction explicite de l'utilisateur ; le pipeline v2 n'a plus aucune écriture de suppression |
| D3 | Note de conception marquée « revue en phase 1 » | Instruction explicite ; la conception reste itérable au démarrage du projet |
| D4 | Workflow documenté à 3 environnements (Studio / serveur Gmail / local) | Requête explicite ; reflète l'architecture hébergée + UI Qt locale prévue par AGENTS.md v2 |

### Blocages

Aucun. Pas de validateur Mermaid dans le bac à sable — le schéma reprend la syntaxe éprouvée du `workflow.md` v1 (mêmes formes/classes), à valider au rendu sur poste de travail.

### État en fin de séance

Livrables de conception committés sur `dev` et poussés sur `origin/dev` en fin de séance (push direct sans PR, sur demande explicite de l'utilisateur). Fin de séance du 27/11/2026. Reste à créer : `docs/projet/plan-macro.md` + `kanban.md`, `src/`, `tests/`, `.github/workflows/ci.yml`.

---

## Séance du 30/11/2026 — revue des retours sur conception.md

### Contexte

Retours de l'utilisateur sur `docs/design/conception.md` (7 points : UI locale, observabilité,
architecture technique, normalisation des libellés, références documentaires, périmètre et
configuration, usage). Consultation de la documentation Mistral (Studio Apps + capabilities,
observability, workflows executions/core concepts/events, managed agents, prompt caching) et du
dépôt v1 pour la définition des références héritées (C1–C6, D46/D47/D54/D63, règle E).

### Actions réalisées

- `docs/architecture/validation.md` créé : définition canonique **autonome** des contrôles C1–C6
  pour la v2 (recalcul des empreintes via le connecteur Gmail) + normalisation Unicode (NFC).
- `docs/design/decisions.md` créé : règle E ; décisions v1 reprises **définies intégralement**
  (D2, D43, D46, D47, D54, D63) ; normalisation des libellés ; décisions de la revue D1–D12.
- `docs/design/conception.md` amendée : statut, §1.2/§1.3 (UI web Studio, dédoublonnage hors
  périmètre), §2 (rôle de Postgres / frontend optionnel / agents managés), §3, §4 (étapes 5 et 6,
  §4.1 options d'exécution normalisées + tous les non lus en une exécution, §4.2 interruption
  propre), §5 (agents managés, normalisation des libellés), §6 (références locales), §8 (UI :
  réponse), §9 (observabilité), §12 (points ouverts), §13 (références).
- `docs/design/workflow.md` réécrit : 2 environnements (Studio avec frontend web + API + Postgres,
  serveur Gmail), input normalisé du run, étape 5 hors périmètre, nœud d'interruption propre,
  mécanismes transverses (observabilité, métriques tokens) — références v1 remplacées par des
  définitions locales.

### Réponses aux 7 points (détaillées dans `docs/design/decisions.md`)

1. **UI** : oui, implémentable directement dans Mistral Studio via la capability web frontend
   (`tanstack-start`) de l'app, hébergée avec auth fournie. Streamlit : pas une capability native
   (module custom non supporté) — non retenu. Qt locale : écartée comme redondante (D1).
2. **Observabilité** : dates/durées natifs (exécutions Studio : statuts horodatés, historique,
   timeline live, traces OTel par span avec entrée/sortie/latence/tokens/statut) ; tokens
   entrée/sortie/cache natifs au niveau `usage` (`prompt_tokens_details.cached_tokens`) et Admin
   Panel › Usage ; Trace Explorer complet = org Enterprise. Fonctionnalité additionnelle actée :
   métriques par run (dates, durées, tokens entrée/sortie/cache) persistées dans le rapport final
   Postgres (D5).
3. **Architecture** : Postgres = BDD applicative de l'app (checkpoints, historique, rapports,
   métriques) — remplace les checkpoints JSON locaux (D2) ; le « frontend optionnel » Studio est
   la capability web frontend, **pas** l'UI Qt locale (D3) ; agents **persistants managés** oui
   (`mistralai-agents`, `agents deploy`), plus de `chat.completion` éphémère (D4).
4. **Libellés** : normalisation NFC, alphabet latin étendu (accents français), ≤ 225 caractères,
   préfixe `Agent/`, système en ASCII dur (D6).
5. **Références** : toutes les références héritées (C1–C6, règle E, D2/D43/D46/D47/D54/D63) sont
   désormais définies dans le dépôt v2 (`validation.md` + `decisions.md`) (D7).
6. **Périmètre/config** : dédoublonnage hors périmètre initial, option ultérieure (D8) ; dry-run
   par défaut validé + option explicite `mode: "dry-run"|"reel"` (D9) ; tous les non lus en une
   seule exécution, `--tout` implicite non repris, contraintes documentées (D10) ; interruption
   propre native (`cancel`/`terminate` API + UI Studio, timeout auto) + idempotence (D11).
7. **Usage** : rapport final = JSON complet du run persisté en Postgres, exposé par l'API
   (`GET /runs`, `GET /runs/{run_id}/rapport`) et le frontend web ; résumé = agrégats dérivés
   présentés dans l'UI ; mise à disposition via l'app uniquement (D12).

### Décisions clés

| # | Décision | Justification |
| --- | --- | --- |
| D1 | UI de supervision = frontend web de l'app Studio (`tanstack-start`) ; UI Qt locale écartée ; Streamlit non retenu | Natif Studio, zéro dépendance machine locale ; `AGENTS.md`/`pyproject.toml` à aligner en phase 1 |
| D2 | Postgres = BDD applicative de l'app (checkpoints, historique, rapports, métriques) | Plus de machine locale en v2 pour les checkpoints JSON |
| D3 | « Frontend optionnel » Studio ≠ UI Qt locale | Lève l'ambiguïté de la §2 |
| D4 | Agents persistants managés (`agents deploy`) ; plus de `chat.completion` éphémère | Durabilité/reprise fournies par la plateforme ; définitions versionnées dans le dépôt |
| D5 | Observabilité : natif partiel + métriques par run (tokens entrée/sortie/cache, dates, durées) dans le rapport final Postgres | Indépendance vis-à-vis du tier Enterprise pour le Trace Explorer |
| D6 | Normalisation des libellés : NFC, latin étendu, ≤ 225 caractères, préfixe `Agent/` | Point 4 validé par l'utilisateur |
| D7 | Références héritées définies dans le dépôt v2 | Point 5 : les références sont utiles, donc documentées localement |
| D8 | Dédoublonnage (étape 5) hors périmètre initial | Point 6 validé par l'utilisateur |
| D9 | Dry-run par défaut (règle E) + option explicite `mode: "dry-run"\|"reel"`, `run_id?` | Point 6 validé ; nommage normalisé des options d'exécution |
| D10 | Tous les non lus en une seule exécution (`--tout` implicite) ; contraintes documentées | Point 6 validé ; faisable avec execution_timeout, continue-as-new, 2 Mo I/O, retry, gardes anti-boucle |
| D11 | Interruption propre native (cancel/terminate API + UI Studio, timeout auto) + idempotence libellés/checkpoints | Point 6 |
| D12 | Rapport final (JSON, Postgres, API + frontend web) vs résumé (agrégats, UI) ; restitution via l'app uniquement | Point 7 |

### Blocages

Consignés dans `BLOCKERS.md` (tier Enterprise pour le Trace Explorer, Apps en public preview/plan
payant, alignement `AGENTS.md` en attente de validation phase 1, quotas Apps à confirmer).

### État en fin de séance

Livrables de conception committés localement sur `dev` (pas de push sans demande explicite).
Reste à créer : `docs/projet/plan-macro.md` + `kanban.md`, `src/`, `tests/`,
`.github/workflows/ci.yml` ; aligner `AGENTS.md`/`pyproject.toml` avec D1 en phase 1.

---

## Séance du 30/11/2026 (suite) — questions : configuration administrateur et purge

### Contexte

Deux questions de l'utilisateur sur la v2 : (1) comment l'administrateur modifie les fichiers de
configuration ou leurs équivalents (v1 : `labels.yaml`, `settings.yaml`) ; (2) un mécanisme de
purge est-il prévu pour la journalisation et les éléments d'exécution, et quels éléments sont
éligibles. Consultation de la doc Mistral (Secrets Manager, deploy app/secrets+runtime
configuration, Prompts versions/alias, Gouvernance/rétention, agents sessions).

### Réponses actées

1. **Configuration (D13, détaillée dans `docs/design/decisions.md`)** — quatre canaux :
   secrets → Secrets Manager / onglet Secrets de l'app par module (env var lue au boot,
   redémarrage manuel après changement) ; env runtime non secrète → configuration runtime de
   l'app dans Studio, sans redéploiement ; fichiers du dépôt (prompts, schémas, allow-list,
   défauts) → commit + `mistral deploy` (option : Prompts Studio avec versions/alias `production`,
   promotion sans redéploiement) ; **config applicative à chaud** (registre de libellés,
   paramètres ajustables dont la rétention de purge) → **tables Postgres + UI admin de l'app**
   (auth plateforme, historique), seed embarqué dans le déploiement, renommage de libellé via
   endpoint admin dédié (équivalent `migrate-labels` v1). Priorité : env > Postgres > dépôt >
   constantes du code.
2. **Purge (D14)** — natif plateforme : traces 30 j (redactées client-side par défaut), entrées/
   sorties API 30 j glissants sauf ZDR (ZDR exclu des produits stateful : agents/sessions/traces),
   historiques d'exécution purgés à la rétention du namespace, sessions d'agents annulées
   explicitement à la fin de chaque run. Propre à l'app : **run de purge planifié** (workflow
   séparé, hebdo) supprimant en Postgres checkpoints/rapports détaillés des runs terminés de plus
   de `retention_runs_jours` (config admin, ex. 90 j) + historique de config ; conservés :
   agrégats (résumés, métriques tokens), libellés Gmail (jamais purgés par l'app), secrets
   (rotation). Le contenu des messages ne persiste pas en Postgres (ids, libellés, empreintes).

### Actions réalisées

- `docs/design/decisions.md` : sections D13 (canaux de configuration) et D14 (purge/rétention).
- `docs/design/conception.md` : §7.1 (canaux de configuration) et §7.2 (purge et rétention) ;
  §13 (références Secrets Manager, deploy app, Prompts, Gouvernance).
- `docs/design/workflow.md` : mécanismes transverses complétés (configuration administrateur,
  run de purge planifié).

### Décisions clés

| # | Décision | Justification |
| --- | --- | --- |
| D13 | Quatre canaux de configuration (secrets Studio / env runtime / dépôt+deploy / Postgres+UI admin), priorité env > Postgres > dépôt > code | Couvre secrets, ajustements runtime sans redeploy, config versionnée avec le code, et config opérationnelle (libellés) éditable à chaud avec auth |
| D14 | Purge : natif plateforme (traces 30 j, historiques namespace, sessions annulées par run) + run de purge planifié en Postgres (`retention_runs_jours`, ex. 90 j) ; agrégats conservés ; libellés Gmail et secrets non purgés | Journalisation et éléments d'exécution purgés ; état du pipeline (libellés) et agrégats conservés ; contenu des messages non persisté en Postgres |

### Blocages

Ajoutés dans `BLOCKERS.md` : B5 (rétention exacte côté plateforme — historiques d'exécution, logs
modules, sessions agents — non documentée publiquement), B6 (ZDR hors agents/traces ; vérifier la
redaction client-side effective sur nos spans en phase 1).

### État en fin de séance

Modifications committées sur `dev` puis **poussées sur `origin/dev` sur demande explicite de
l'utilisateur** (`173211e`, `d57c83f`, `8ddc729`) pour revue des documents.

---

## Séance du 30/11/2026 (3) — work breakdown (plan macro + kanban v2)

### Contexte

Passage au découpage du projet : grandes phases d'implémentation au regard du workflow de
`docs/design/workflow.md`. Appui sur le plan macro et le kanban de la v1 (structure reprise).

### Actions réalisées

- `docs/projet/plan-macro.md` créé : 10 macro-phases (1 fondations app Studio, 2 contrats+C1–C6,
  3 registre de libellés/config Postgres+admin, 4 connecteur Gmail+couche outils, 5 agents
  managés, 6 workflow du run de tri, 7 API/persistance+métriques, 8 frontend web de supervision,
  9 transverses ops (schedules, purge, observabilité), 10 tests+recette dry-run puis réel) ;
  principes directeurs, arborescence visée, ordre de développement (classification développée
  avant spam, ordre d'exécution spam→classification imposé par le workflow), précautions
  transverses.
- `docs/projet/kanban.md` créé : structure (5 colonnes en id uniquement, descriptions triées,
  fiches `docs/projet/tasks/TSKnn_*.md` au passage en En cours, dépendances `→ #TSKnn` déclarées
  sur la tâche dépendante, Doing si dépendances Review/Done) + 24 tâches TSK01–TSK24 toutes en
  « À faire », avec dépendances.

### Décisions clés

| # | Décision | Justification |
| --- | --- | --- |
| D1 | 10 macro-phases comme ci-dessus ; ordre 1→2→3→4→6→5→7→8→9→10 | Alignement sur workflow.md (environnements Studio/Gmail, étapes 0–6, transverses) ; squelette bout-en-bout en dry-run avant les agents |
| D2 | Développement : agent classification avant agent spam ; exécution : spam avant classification | Raison v1 (D34 v1) : la classification valide contrats + C6/empreintes avant réutilisation ; l'ordre du run reste imposé par workflow.md |
| D3 | 24 tâches TSK01–TSK24, toutes « À faire », dépendances déclarées sur la tâche dépendante | Convention kanban AGENTS.md v2 (TSKnn, fiches tasks/) |
| D4 | Étape 5 (dédoublonnage) = stub, aucune tâche dédiée (hors périmètre, D8) | Décision revue du 30/11 |

### Blocages

Aucun nouveau (B1–B6 inchangés dans `BLOCKERS.md`).

### État en fin de séance

Commit local sur `dev` (push sur `origin/dev` sur demande explicite de l'utilisateur).

---

## Séance du 30/11/2026 (4) — découpage de la phase 1 (fondations app Studio)

### Contexte

La séance porte sur la **phase 1** du [plan macro](docs/projet/plan-macro.md) (fondations de
l'app Mistral Studio). Les autres phases seront traitées lors de prochaines séances.

### Actions réalisées

- `docs/projet/kanban.md` mis à jour : la phase 1 est découpée en **7 tâches TSK01–TSK07**
  (pré-requis compte/outillage ; scaffolding `mistral init --preset app` ; Dockerfiles + premier
  `mistral deploy` + vérifications ; secrets & config runtime (`.env.example` v2 sans `GOOGLE_*`) ;
  CI GitHub Actions ; dev local documenté (`mistral dev`) ; alignement `AGENTS.md`/`pyproject.toml`
  avec D1, résolution de B3) ; les phases suivantes sont renumérotées en conséquence
  (TSK08–TSK28, 28 tâches au total), toutes en « À faire », dépendances `→ #TSKnn` mises à jour.
- `docs/projet/plan-macro.md` inchangé (la phase 1 y est déjà décrite au niveau macro).

### Décisions clés

| # | Décision | Justification |
| --- | --- | --- |
| D1 | Phase 1 = TSK01–TSK07 ; renumérotation globale TSK01–TSK28 pour garder chaque phase contiguë | Convention kanban (ids triés par phase) ; aucune tâche commencée, renumérotation sans impact |
| D2 | TSK01 (pré-requis compte/plan/rôles/CLI) est une tâche « côté utilisateur/admin », préalable à tout scaffolding | Plan Apps hors Free (B2), rôles Studio, clé API service account (gouvernance) |
| D3 | TSK07 (alignement AGENTS.md/pyproject avec D1) inclus dans la phase 1 avec validation utilisateur requise | Point ouvert §12 de conception.md arbitré en phase 1 ; résout B3 |

### Blocages

Aucun nouveau (B1–B6 inchangés).

### État en fin de séance

Commit local sur `dev` (push sur `origin/dev` sur demande explicite de l'utilisateur). Prochaine
étape proposée : démarrer TSK01 puis TSK02 (scaffolding) selon instruction.

---

## Séance du 30/11/2026 (5) — TSK01 : questions/réponses et statut des pré-requis

### Contexte

L'utilisateur travaille TSK01 (pré-requis compte et outillage) et demande des précisions.

### Réponses actées

- **Mistral CLI ≠ Vibe** : le Mistral CLI (binaire bun, `curl -fsSL https://mistral.ai/cli/install.sh | bash`)
  est l'outil Studio (`login`, `init --preset app`, `dev`, `deploy`, `apps`, `context`) ; Vibe
  (`mistral-vibe`) est l'agent de codage, sans rapport avec le déploiement.
- **Docker** : uniquement en **local** pour `mistral dev` (Postgres locale en conteneur ; sans
  Docker, dev démarre sans BDD). Rien sur GitHub. Pour `mistral deploy`, ce sont les Dockerfiles
  du dépôt qui sont buildés sur Mistral Cloud. Vérifier localement : `docker --version`.
- **`mistral login`** : commande CLI ouvrant le navigateur en SSO avec le même compte que l'UI
  Studio ; le CLI agit ensuite en votre nom. Org/workspace : un seul org et un workspace par
  défaut confirmés → aucun choix à faire (`mistral context show` affiche le défaut).
- **Dépôt** : le déploiement se fait **par commit poussé sur GitHub** (`origin`, branche `dev`)
  ; `mistral deploy` (clone local + session `mistral login`) build et déploie ce commit poussé,
  lu depuis GitHub (repo accessible au compte Mistral). `mistral.json` mémorise la cible au 1er
  déploiement.

### Confirmations utilisateur (TSK01)

- Compte **pro personnel** (pas Enterprise) avec accès confirmé aux **Apps, agents managés,
  Secrets Manager** ; un seul org + workspace par défaut ; rôles **administrateur et développeur**
  sur le workspace. Python 3.14 confirmé.
- **Clé API de compte de service** créée et renseignée dans le **Secrets Manager** ; expiration
  différée (nouvelle clé + rotation une fois le projet opérationnel).
- Point A/B/C/D de la checklist TSK01 couverts ; TSK01 en cours côté utilisateur.

### Blocages

- **B1 levé** : pas de tier Enterprise → pas de Trace Explorer/audit logs ; observabilité =
  page d'exécution (traces 30 j) + métriques par run du rapport final (D5).
- **B2 levé** pour le plan (pro inclut Apps/agents/Secrets Manager) ; reste : Apps en public
  preview.

### État en fin de séance

Commit local sur `dev` (push sur `origin/dev` sur demande explicite de l'utilisateur).

---

## Séance du 30/11/2026 (6) — TSK01/TSK06 : Docker est-il obligatoire ? (poste Windows 11)

### Contexte

L'utilisateur (poste Windows 11, Python installé, ne connaît pas Docker) demande si Docker est
obligatoire et comment l'installer sur un PC standard.

### Réponses actées

- **Docker non obligatoire** : il ne sert qu'à `mistral dev` en local (Postgres locale en
  conteneur ; sans Docker, `mistral dev` démarre sans BDD, ou avec `DATABASE_URL` vers une
  Postgres externe). `mistral deploy` ne requiert **pas** Docker local : les Dockerfiles du
  commit poussé sur GitHub sont buildés sur Mistral Cloud. La CI (GitHub Actions) et les tests
  locaux du dépôt (uv + pytest, mocks) n'en ont pas besoin non plus.
- **Deux options** : (A) itération par commit+push+`mistral deploy`, tests locaux uv/pytest sans
  BDD — recommandé pour démarrer ; (B) `mistral dev` complet avec Postgres locale via **Docker
  Desktop sur Windows 11** : possible sur un PC standard (WSL2 via `wsl --install` en PowerShell
  admin, virtualisation matérielle activée dans le BIOS, ~4 Go RAM, gratuit pour un usage
  personnel, backend WSL2 ≥ 2.1.5 recommandé) ; conteneurs `mistral-dev-*`.
- **Mistral CLI sur Windows 11** : installateur PowerShell de `mistral.ai/cli` (le `curl|bash`
  des docs est macOS/Linux) ; pré-requis git + bun (install natif Windows
  `powershell -c "irm bun.sh/install.ps1|iex"`, ou `MISTRAL_INSTALL_BUN=1` pour que l'installeur
  du CLI installe bun).
- **Python système non nécessaire** pour les modules de l'app (dépendances propres par module :
  `mistral install` = `uv lock` + `bun install` ; build Docker en production) ; Python/uv local =
  outillage du dépôt (tests, lint).

### Actions réalisées

- `docs/projet/kanban.md` : descriptions TSK01 (CLI Windows, bun, Docker non obligatoire,
  confirmations du 30/11) et TSK06 (Docker facultatif, options A/B) mises à jour.

### Blocages

Aucun nouveau (B1/B2 levés précédemment ; B3–B6 inchangés).

### État en fin de séance

Commit local sur `dev` (push sur `origin/dev` sur demande explicite de l'utilisateur).

---

## Séance du 30/11/2026 (7) — périmètre : développement réalisé dans Vibe Code Web

### Contexte

L'utilisateur demande si Docker et le Mistral CLI sont nécessaires sur son poste Windows 11,
sachant que le développement sera fait dans Vibe Code Web.

### Réponse actée

- **Non, rien à installer sur le poste utilisateur.** L'environnement de développement est le bac
  à sable Vibe Code Web, qui embarque déjà : Mistral CLI v0.18.1, bun 1.4.0, git 2.47.3, uv
  0.11.16, Docker 26.1.5 — plus un accès direct au Studio de l'utilisateur via les outils MCP
  `mistral_mcp_*` (apps, déploiements, workflows, connecteurs, secrets, logs, exécutions).
- Le CLI du bac à sable n'est pas connecté en SSO (`mistral login` ouvre un navigateur —
  impossible ici ; `mistral context show` → « Not signed in ») : le déploiement s'y fera **par
  clé API** (voie « Deploy with an API key » de la doc). La clé de service account reste dans le
  Secrets Manager ; sa valeur n'est jamais copiée, affichée ni loguée.
- **Poste utilisateur = navigateur uniquement** : UI Studio (app, exécutions, traces, secrets),
  GitHub (revue docs/PR), consentement du connecteur Gmail (dans Studio, phase 4). Git local
  optionnel pour revue du code.
- **Docker** : présent dans le bac à sable mais vraisemblablement inutile (`mistral deploy` build
  les Dockerfiles du commit poussé sur Mistral Cloud ; itération par commit+push+deploy plutôt
  que `mistral dev` local).

### Actions réalisées

- `docs/projet/kanban.md` : TSK01 (outillage exécuté dans le bac à sable Vibe Code Web ; poste
  utilisateur = navigateur ; déploiement par clé API) et TSK06 (`mistral dev` optionnel)
  précisés.

### Blocages

Aucun nouveau.

### État en fin de séance

Commit local sur `dev` (push sur `origin/dev` sur demande explicite de l'utilisateur).

---

## Séance du 30/11/2026 (8) — guide d'installation Windows 11 (sous-tâche TSK01)

### Contexte

L'utilisateur clarifie que « Mistral Studio » = la console web (console.mistral.ai) — la confusion
est levée. Il demande un document détaillé d'installation de l'environnement de travail sur un
poste Windows 11 (optionnel : le développement se fait dans Vibe Code Web ; le poste ne sert que
pour une éventuelle revue du code en local), à inclure comme sous-tâche de TSK01.

### Actions réalisées

- `installation/guide-installation-windows11.md` créé : périmètre (poste optionnel, navigateur
  suffisant sinon), pré-requis (git, uv, CLI+bun optionnels, Docker Desktop optionnel), clone du
  dépôt, env uv (`uv venv` / `uv sync --no-install-project`, règle `uv.lock` committé), tests/lint
  (chemins `.venv\Scripts\` sous Windows), CLI local (`mistral login` SSO, `mistral context show`,
  déploiement par clé API sans jamais mettre la clé dans le dépôt), `mistral dev` + Docker
  Desktop (WSL2, virtualisation BIOS, ~4 Go RAM, gratuit perso ; `mistral deploy` sans Docker
  local), secrets (Secrets Manager, plus d'`init_oauth.py` en v2 — consentement via le
  connecteur Gmail dans Studio), checklist, dépannage, références.
- Kanban : **TSK01 passée en « En cours »**, fiche créée
  (`docs/projet/tasks/TSK01_prerequis_compte_outillage.md`) avec sous-tâches cochées (compte/rôles
  confirmés, clé service account dans Secrets Manager, outillage bac à sable, guide livré) et
  sous-tâche restante (premier `mistral deploy` par clé API à valider en TSK03) ; description TSK01
  mise à jour (sous-tâche guide incluse).

### Décisions clés

| # | Décision | Justification |
| --- | --- | --- |
| D1 | Guide Windows 11 livré sous `installation/guide-installation-windows11.md`, en sous-tâche de TSK01 | Structure reprise de la v1 (`installation/`) ; README v2 référence déjà `installation/` |
| D2 | Poste Windows 11 documenté comme **optionnel** (navigateur suffisant) ; développement effectif dans Vibe Code Web | Décision de périmètre de la séance 7 |

### Blocages

Aucun nouveau.

### État en fin de séance

Commit local sur `dev` (push sur `origin/dev` sur demande explicite de l'utilisateur). TSK01 en
cours (reste : validation du premier déploiement par clé API, en TSK03).

**Fin de séance du 30/11/2026** : push de tous les changements sur `origin/dev` effectué sur
demande explicite de l'utilisateur (`8ddc729..78ae6d6`, 7 commits : work breakdown, clarifications
TSK01/TSK06, guide Windows 11 + fiche TSK01, logs de séance). L'utilisateur teste
l'installation optionnelle de son poste Windows 11 via `installation/guide-installation-windows11.md`.
**Prochaine séance : TSK02** (scaffolding `mistral init --preset app` dans le bac à sable Vibe Code
Web). Blocages ouverts restants : B3 (alignement AGENTS.md/pyproject avec D1), B4 (quotas Apps),
B5 (rétentions plateforme), B6 (redaction traces/ZDR).

---

## Séance du 01/12/2026 — workflow CI (déclenché sur PR dev → main uniquement)

### Contexte

Séance minimale demandée par l'utilisateur : installer un workflow CI GitHub Actions sur le dépôt,
déclenché **uniquement** à la soumission d'une PR de fusion de `dev` vers `main` (base `main`,
tête `dev`) ; créer le fichier workflow (« CI.yml »).

### Actions réalisées

- `.github/workflows/ci.yml` créé (chemin imposé par GitHub Actions, nom conforme à AGENTS.md §CI
  et kanban TSK05) : déclencheur `pull_request` (types `opened`/`synchronize`/`reopened`) filtré
  sur la branche de base `main`, job conditionné à `github.head_ref == 'dev'` ; étapes conformes à
  AGENTS.md §CI : checkout, `setup-uv`, libs Qt système (apt), `uv venv` +
  `uv sync --no-install-project --locked`, `compileall -q src`, `pyflakes src`,
  `QT_QPA_PLATFORM=offscreen .venv/bin/python -m pytest tests/ -q`.
- YAML validé (parse PyYAML : `on.pull_request.branches=[main]`, condition du job OK).
- SESSIONS.md mis à jour (cette entrée). Kanban non modifié (TSK05 dépend de TSK02, non faite ;
  pas de passage en Doing).

### Décisions clées

| # | Décision | Justification |
| --- | --- | --- |
| D1 | Déclenchement **uniquement** `pull_request` base `main` + tête `dev` (ni push, ni `workflow_dispatch`) | Demande explicite de l'utilisateur ; écarte AGENTS.md §CI et kanban TSK05 (push + PR vers `main` + `workflow_dispatch`) → à ré-aligner |
| D2 | Étapes qualité conformes à AGENTS.md §CI, telles quelles | `src/` et `tests/` n'existent pas encore (TSK02) → la CI sera rouge sur une PR dev → main ouverte avant TSK02 |
| D3 | Actions épinglées sur tags majeurs récents : `actions/checkout@v6`, `astral-sh/setup-uv@v7` | Node 20 retiré des runners GitHub le 23/09/2026 ; v6/v7 sont node24 |

### Blocages

Aucun nouveau.

### État en fin de séance

Commit local sur `dev` (push sur `origin/dev` sur demande explicite de l'utilisateur). Reste :
TSK02 (scaffolding `src/`/`tests/`, pré-requis à une CI verte sur PR dev → main), badge CI dans le
README (TSK05), alignement AGENTS.md §CI / kanban TSK05 sur le déclenchement « PR uniquement »,
puis ouverture de la PR dev → main et merge (à la charge de l'utilisateur).

---

## Séance du 01/12/2026 (2) — alignement AGENTS.md §CI (déclenchement PR uniquement)

### Contexte

L'utilisateur valide la réécriture de la ligne de déclenchement dans AGENTS.md §CI (séance du
01/12) et demande si le README / TSK05 comportent aussi quelque chose à changer. TSK02 reportée à
une séance ultérieure ; README laissé en l'état.

### Actions réalisées

- `AGENTS.md:98` réécrite : `.github/workflows/ci.yml` décrit comme déclenché **uniquement** sur
  `pull_request` de `dev` vers `main` (base `main`, tête `dev`, types `opened`/`synchronize`/
  `reopened`), sans `push` ni `workflow_dispatch`. Le reste de la section CI (étapes, lint `src/`
  uniquement) est inchangé et conforme au workflow.
- SESSIONS.md mis à jour (cette entrée).

### Décisions clées

| # | Décision | Justification |
| --- | --- | --- |
| D1 | README inchangé : **pas de badge CI** | Demande explicite de l'utilisateur ; de plus un badge reflète les runs de la branche par défaut (`main`) et le workflow ne tourne que sur les PR → le badge n'afficherait aucune donnée |
| D2 | Description de TSK05 (`docs/projet/kanban.md`) non modifiée pour l'instant | À aligner à la reprise de TSK05 (déclenchement « PR uniquement », mention du badge retirée) |

### Blocages

Aucun nouveau.

### État en fin de séance

Commit local sur `dev` (push sur `origin/dev` sur demande explicite de l'utilisateur). Reste :
TSK02 (scaffolding `src/`/`tests/`), alignement de la description TSK05 à sa reprise, push des
commits locaux sur demande, puis PR dev → main et merge (à la charge de l'utilisateur).

**Fin de séance du 01/12/2026** : push des 3 commits sur `origin/dev` effectué sur demande
explicite de l'utilisateur (`01d50ec..0fbbf08` : `5a57409` workflow CI déclenché sur PR dev → main
uniquement, `0d30122` alignement AGENTS.md §CI, logs de séance). Alignement de la description TSK05
(déclenchement + badge README) acté pour le traitement de la tâche TSK05. **Prochaine séance :
TSK02** (scaffolding). Blocages ouverts inchangés : B3, B4, B5, B6.

---

## Séance du 10/12/2026 — appropriation : installation de l'environnement de travail (poste Windows 11, TSK01)

### Contexte

Séance d'appropriation entièrement consacrée au guide `installation/guide-installation-windows11.md`
(fil conducteur), en questions/réponses : pré-requis, uv, Mistral CLI + bun, WSL2, Docker/conteneurs,
composants hébergés (Mistral Cloud) vs poste local, dev local (`mistral dev`) vs build/déploiement
(par commit). Aucune conception ni implémentation. L'utilisateur a ensuite installé les outils sur
son poste Windows 11.

### Réponses actées / points clés

- **Mistral CLI** : outil Studio (binaire unique `mistral` ; `dev`/`deploy`/`init` = sous-commandes),
  **macOS/Linux uniquement** selon la doc officielle (`curl -fsSL https://mistral.ai/cli/install.sh |
  bash`) — **pas de version Windows native** (contrairement à ce qu'indiquait le guide) → sur
  Windows 11, l'utiliser dans **WSL2**. bun existe en natif Windows mais sert surtout côté WSL pour
  le CLI (`MISTRAL_INSTALL_BUN=1`).
- **Docker** : Docker Desktop installé sur Windows avec **backend WSL2** ; le CLI `docker` est alors
  disponible dans WSL ; les conteneurs (ex. Postgres `mistral-dev-*` de `mistral dev`) tournent dans
  la VM WSL2. `docker info` en erreur = Docker Desktop arrêté ou intégration WSL de la distro
  désactivée. Déploiement = build des Dockerfiles du commit poussé sur Mistral Cloud (pas de Docker
  local requis).
- **WSL2** = environnement Linux isolé : les outils utilisés depuis WSL s'y installent (git, uv via
  `curl -LsSf https://astral.sh/uv/install.sh | sh`, CLI). Le venv Windows (`.venv\Scripts\`) et le
  venv WSL (`.venv/bin`) sont distincts ; l'activation du venv n'est pas requise avec uv (`uv sync`
  cible le `.venv` du projet ; nom custom via `UV_PROJECT_ENVIRONMENT`).
- **Tests unitaires** du dépôt : poste Windows + venv, sans Postgres/Docker/WSL (mocks). WSL +
  Docker uniquement pour `mistral dev` en local.
- **Composants v2** : tous hébergés sur Mistral Cloud (API FastAPI, worker workflows, frontend
  tanstack-start, Postgres applicative, agents managés, connecteur Gmail, Secrets Manager,
  triggers) ; le poste local n'héberge rien en production.

### Actions réalisées

- `installation/guide-installation-windows11.md` corrigé (§1 pré-requis, §5 commandes CLI en WSL2,
  §8 checklist, §9 dépannage) : commit `ae7bcca`, push `origin/dev` sur demande explicite.
- Poste utilisateur installé et vérifié : git 2.53.0 (WSL), uv 0.13.13 (WSL) + uv 0.13.5 (Windows),
  Python 3.14.6 dans `.venv` Windows, `.venv-wsl` créé, `mistral v0.23` (contexte TSC | Général),
  Docker Desktop 29.10.1 fonctionnel (`docker info` OK, noyau WSL2).
- Kanban : description TSK01 corrigée (CLI dans WSL2, plus d'« installateur PowerShell ») et
  **TSK01 déplacée en « Terminé »** ; fiche `docs/projet/tasks/TSK01_prerequis_compte_outillage.md`
  : historique « 10/12/2026 : En cours → Terminé ».
- SESSIONS.md : cette entrée.

### Décisions clés

| # | Décision | Justification |
| --- | --- | --- |
| D1 | TSK01 passée en **Terminé** | Pré-requis satisfaits (compte pro/rôles admin+dev, clé service account dans le Secrets Manager, outillage bac à sable Vibe Code Web, guide Windows 11 livré et corrigé) ; le premier `mistral deploy` par clé API reste à valider en TSK03 |
| D2 | Guide + kanban corrigés : Mistral CLI = WSL2 sous Windows 11, pas de build Windows natif | Doc officielle mistral.ai (macOS/Linux x64/arm64 uniquement), vérifiée le 10/12/2026 |

### Blocages

Aucun nouveau (B3–B6 inchangés dans `BLOCKERS.md`).

### État en fin de séance

Commits poussés sur `origin/dev` sur demande explicite de l'utilisateur (`ae7bcca` guide corrigé ;
commit de fin de séance kanban/fiche/SESSIONS). **Prochaine séance : TSK02** (scaffolding
`mistral init --preset app` dans le bac à sable Vibe Code Web).

---

## Séance du 15/12/2026 — TSK02 : scaffolding de l'app (`mistral init --preset app`)

### Contexte

TSK01 Terminé (séance du 10/12/2026). Démarrage de TSK02 (scaffolding de l'app Mistral Studio dans
le dépôt) dans le bac à sable Vibe Code Web. Poste utilisateur : clone déjà en place, simple
`git pull` sur `dev` suffisant pour se synchroniser.

### Actions réalisées

- `mistral init --preset app --yes` exécuté dans un répertoire temporaire (`/tmp/scaffold-app`) car
  le CLI v0.25.0 exige un dossier vide pour `--here` ; contenu déplacé à la racine du dépôt.
- Capabilities ajoutées manuellement (non incluses dans le preset) :
  `mistral apps capability add workflows` (module `apps/worker` + `Dockerfile.worker`) et
  `mistral apps capability add observability`.
- `mistral.json` revu : 4 modules — `api` (fastapi, port 3000, route `/api`), `web`
  (tanstack-start, port 3001, route `/`), `postgres` (managed), `worker` (platform workflows) ;
  Dockerfiles dans `deploy/docker/` (api, web, worker).
- Fichiers en conflit fusionnés/remplacés : `.gitattributes` (fusion), `.gitignore` (fusion
  outillage + node/bun/nx), `.env.example` (remplacé par le template app — nettoyage v2 en TSK04),
  `pyproject.toml` + `uv.lock` (remplacés par le workspace uv de l'app — outillage dépôt
  pytest/pyflakes à réintégrer en TSK07).
- Kanban : TSK02 passée en **En cours** ; fiche créée
  (`docs/projet/tasks/TSK02_scaffolding_app.md`).

### Décisions clés

| # | Décision | Justification |
| --- | --- | --- |
| D1 | Scaffolding dans un dir temporaire puis déplacement (CLI exige dir vide) | Contrainte du CLI v0.25.0 ; préserve les fichiers existants du dépôt |
| D2 | `pyproject.toml`/`uv.lock` remplacés par ceux du workspace app | C'est le scaffolding de l'app ; l'outillage du dépôt (pytest/pyflakes sur `src/`/`tests/`) est réintégré en TSK07 avec l'alignement AGENTS.md |
| D3 | `.env.example` remplacé par le template app | Celui de la v1 contenait `GOOGLE_*` (obsolète en v2) ; TSK04 fera le nettoyage définitif |

### Blocages

Aucun nouveau.

### État en fin de séance

Commit local sur `dev` (push sur `origin/dev` sur demande explicite de l'utilisateur). TSK02 en
cours — passage en « En revue » après revue utilisateur du `mistral.json` et de la structure
générée. Prochaine tâche : TSK03 (Dockerfiles + premier `mistral deploy`).

---

## Séance du 15/12/2026 (2) — TSK03 : scaffolding OK, déploiement bloqué (plan INDIVIDUAL)

### Contexte

TSK02 poussée sur `origin/dev` sur autorisation explicite (`25790b8`), puis kanban TSK02 → En
revue / TSK03 → En cours (`40f836e`, poussé). Lancement de `mistral deploy` pour TSK03.

### Actions réalisées

- `mistral deploy --yes --json` exécuté deux fois depuis le bac à sable (clé API service account
  présente en env `MISTRAL_API_KEY`, contexte TSC | Général) :
  - 1er essai : refusé car 2 changements non commités (kanban + fiche TSK03) → commit + push
    (`40f836e`) puis relance ;
  - 2e essai : déploiement refusé (exit 3, code `auth`) : « Your plan does not include Apps.
    Upgrade to pay-as-you-go to create apps ». Commit ciblé correctement (`40f836e`, branche dev).
- Vérification via MCP (`whoami`, `list_apps`, `get_usage_limits`) : compte Thomas Soucheleau,
  org TSC / workspace Général, plan **INDIVIDUAL**, `api_payg_active: false`, 0 app.
- `BLOCKERS.md` : **B2 réouvert** — le plan INDIVIDUAL n'inclut pas les Apps ; upgrade
  pay-as-you-go requis (action utilisateur, décision de coût).
- Fiche TSK03 mise à jour (journal du blocage). Kanban : TSK02 En revue, TSK03 En cours (bloquée).

### Décisions clés

| # | Décision | Justification |
| --- | --- | --- |
| D1 | B2 réouvert (plan INDIVIDUAL constaté, contredit la levée du 30/11) | `get_usage_limits` fait foi : `plan=INDIVIDUAL`, `api_payg_active=false` |
| D2 | TSK03 maintenue en « En cours » mais bloquée | Le scaffolding est prêt ; seul le déploiement manque, en attente de l'upgrade |

### Blocages

**B2 réouvert** : plan INDIVIDUAL → pas d'Apps. Action utilisateur : upgrade pay-as-you-go depuis
console.mistral.ai/upgrade, puis relancer `mistral deploy`.

### État en fin de séance

Commits poussés sur `origin/dev` sur autorisation explicite (`25790b8` TSK02, `40f836e` kanban
TSK03). Commit local en cours (BLOCKERS.md + fiche + SESSIONS.md). **TSK03 bloquée sur B2** :
attente upgrade pay-as-you-go par l'utilisateur. Prochaine action : relancer `mistral deploy` puis
vérifier URL web / API / worker / Postgres.

---

## Séance du 15/12/2026 (3) — TSK03 : déploiement réussi (pay-as-you-go + fix otel)

### Contexte

L'utilisateur active l'option pay-as-you-go sur l'organisation TSC. Relance de `mistral deploy`
pour TSK03.

### Actions réalisées

- Vérification plan via MCP `get_usage_limits` : `api_payg_active: true` (pay-as-you-go actif).
- Push de `a455dda` sur `origin/dev` (autorisation explicite), puis `mistral deploy --yes --json`.
- **1er déploiement partiel** : app créée `github-moanova-gmailagentv2`
  (`01a27a6b-515e-7244-a19f-8c080d657563`), web + api OK, worker en échec.
- Diagnostic logs worker : `ImportError: cannot import name 'LoggingHandler' from
  'opentelemetry.sdk._logs'` — mistralai 3.11.0 incompatible avec opentelemetry-sdk 1.46.1.
- Correctif : override `opentelemetry-api/sdk/exporter-otlp-proto-http/instrumentation-httpx < 1.46`
  dans `pyproject.toml`, `uv lock` (otel ramené à 1.45.3), commit `2704e40` poussé.
- **2e déploiement : OK** (`ok: true`) — worker, api, web déployés sur le commit `2704e40`.
- Vérifications :
  - URL app `https://2c9658e2-github-moanova-gmailage-b17053ee-41fe-46cd-b4-ee6cdcc9.apps.mistral.run`
    répond (HTTP 401 = auth plateforme, serveurs web/api up) ;
  - API healthy (Uvicorn, Postgres prête, migrations OK) → **Postgres créée** ;
  - Worker `github-moanova-gmailagentv2-worker` : `ready: true`, phase `running`, **1 worker actif**.
- Kanban : TSK03 → **En revue**. B2 **levé** dans `BLOCKERS.md`.
- Warning restant (TSK04) : env `MISTRAL_API_KEY`, `OTEL_METRICS_ENDPOINT`, `WORKFLOWS_BASE_URL`,
  `WORKFLOWS_DEPLOYMENT_NAME` à définir dans l'onglet Secrets de l'app Studio.

### Décisions clés

| # | Décision | Justification |
| --- | --- | --- |
| D1 | Cap otel < 1.46 via override-dependencies plutôt que downgrade mistralai | mistralai 3.11.0 est la version cible du projet ; l'override est localisé et réversible |
| D2 | B2 levé | pay-as-you-go actif, déploiement effectif |

### Blocages

Aucun nouveau. B2 levé. Reste TSK04 pour les secrets de l'app.

### État en fin de séance

Commits poussés sur `origin/dev` (`2704e40` fix otel). Commit local en cours (kanban TSK03 →
revue, fiche, B2 levé, SESSIONS.md). **Prochaine tâche : TSK04** (secrets + config runtime).

---

## Séance du 15/12/2026 (4) — TSK04 : secrets et configuration runtime

### Contexte

TSK03 en revue (déployée). TSK04 : renseigner les secrets de l'app dans Studio (warning
`unsetEnv` du déploiement : `MISTRAL_API_KEY`, `OTEL_METRICS_ENDPOINT`, `WORKFLOWS_BASE_URL`,
`WORKFLOWS_DEPLOYMENT_NAME` pour le module api), nettoyer `.env.example`, vérifier `.env` ignoré.

### Actions réalisées

- Analyse du code généré (`packages/py/env/src/env/workflows.py`, `telemetry.py`) + doc Mistral
  pour déterminer les valeurs attendues :
  - `MISTRAL_API_KEY` → référence `secret:workspace:service_key` (Secrets Manager, jamais la valeur ;
    doc : « A reference has the form secret:workspace:<name> ») ;
  - `WORKFLOWS_DEPLOYMENT_NAME` → `github-moanova-gmailagentv2-worker` ;
  - `WORKFLOWS_BASE_URL` → laisser vide (fallback `SERVER_URL`/`https://api.mistral.ai`) ;
  - `OTEL_METRICS_ENDPOINT` → laisser unset (export métriques désactivé). Aucune valeur bidon :
    effets de bord négatifs garantis.
- Réglages effectués par l'utilisateur dans Studio, onglet Secrets, **module api uniquement**
  (normal : seul l'api appelle l'API Mistral ; web passe par le gateway, worker authentifié par
  la plateforme).
- Vérifications bac à sable : `.env.example` sans `GOOGLE_*` (template app, consentement Gmail
  délégué au connecteur en phase 4) ; `.env` ignoré par git (`git check-ignore` OK) ; aucun `.env`
  suivi.
- Kanban : TSK04 → **En cours** ; fiche créée (`docs/projet/tasks/TSK04_secrets_config_runtime.md`).

### Décisions clés

| # | Décision | Justification |
| --- | --- | --- |
| D1 | `WORKFLOWS_BASE_URL` / `OTEL_METRICS_ENDPOINT` non définies (pas de valeur bidon) | Fallback sûrs côté code ; une valeur invalide causerait des erreurs |
| D2 | Secret lié par référence `secret:workspace:service_key`, module api seul | Doc Secrets Manager ; moindre privilège par module |

### Blocages

Aucun.

### État en fin de séance

Commit local (kanban TSK04 → En cours, fiche, SESSIONS.md). **TSK04 en attente de validation
utilisateur** (réglages Studio effectués). Prochaine tâche : TSK05 (CI) ou TSK06/TSK07.

---

## Séance du 15/12/2026 (5) — TSK05 : workflow CI ajusté à l'arborescence app

### Contexte

TSK04 en cours (secrets Studio réglés par l'utilisateur). Traitement de TSK05 : le workflow CI
créé le 01/12 ciblait `src/` (inexistant depuis le scaffolding TSK02) → CI rouge garantie sur PR
dev→main. Option B validée par l'utilisateur.

### Actions réalisées

- `.github/workflows/ci.yml` ajusté : `compileall -q apps packages tests`,
  `pyflakes apps/api/src apps/worker/src packages/py`, `pytest tests apps/api/tests apps/worker/tests -q` ;
  suppression de l'étape apt libs Qt et de `QT_QPA_PLATFORM=offscreen` (UI Qt retirée, D1).
  Déclenchement inchangé : PR `dev`→`main` uniquement. YAML validé.
- Kanban : description TSK05 alignée (PR uniquement, pas de badge, arborescence app), TSK05 →
  **En cours** ; fiche créée (`docs/projet/tasks/TSK05_ci_github_actions.md`).
- Push sur `origin/dev` (autorisation de l'utilisateur).

### Décisions clés

| # | Décision | Justification |
| --- | --- | --- |
| D1 | Cibles CI = `apps`/`packages`/`tests`, lint sur `apps/api/src apps/worker/src packages/py` | Arborescence réelle post-scaffolding ; src/ ne sera pas recréé (TSK07 retire l'UI Qt) |
| D2 | Suppression étape Qt + offscreen | PySide6 retiré du pyproject depuis TSK02 ; plus de tests Qt |

### Blocages

Aucun. Reste : constat d'une CI verte sur PR dev→main (à l'ouverture de la PR).

### État en fin de séance

Commit poussé sur `origin/dev`. **Prochaines tâches** : TSK06 (doc dev local) ou TSK07
(alignement AGENTS.md/pyproject, B3).

---

## Séance du 15/12/2026 (6) — TSK05 : fix CI après 1er run en PR (pyflakes/pytest manquants, pytest-asyncio)

### Contexte

PR dev→main ouverte par l'utilisateur : CI lancée, échec sur `pyflakes` (« No module named
pyflakes »). Diagnostic : depuis TSK02, le `pyproject.toml` workspace app n'avait plus de groupe
dev → pyflakes/pytest absents du `uv.lock`.

### Actions réalisées

- `pyproject.toml` : groupe `dev` restauré (`pytest>=8`, `pyflakes>=3`, `pytest-asyncio>=0.25`)
  + `[tool.pytest.ini_options] asyncio_mode = "auto"` (tests async du scaffolding sans marqueur) ;
  `uv lock` régénéré (121 paquets).
- Workflow CI ajusté et validé localement (31 passed, pyflakes OK, compileall OK) :
  - `uv sync --locked` (au lieu de `--no-install-project`) puis `uv run --all-packages --locked --no-sync`
    pour rendre les packages du workspace (`api`, `worker`, …) importables ;
  - lint `pyflakes apps/api/src apps/worker/src` (packages/py = code généré avec warnings, hors scope) ;
  - pytest `tests apps/api/tests apps/worker/tests --ignore=apps/api/tests/test_metrics.py`
    (3 tests dépendent de la fixture `metric_reader` fournie par la testing capability, non installée).
- Commit + push sur `origin/dev` → la PR se resynchronise automatiquement.

### Décisions clés

| # | Décision | Justification |
| --- | --- | --- |
| D1 | `pytest-asyncio` + `asyncio_mode=auto` | tests async du scaffolding sans marqueur |
| D2 | `--ignore=apps/api/tests/test_metrics.py` en CI | fixture `metric_reader` = testing capability non installée ; à retirer si la capability est ajoutée |

### Blocages

Aucun.

### État en fin de séance

Commit poussé. CI de la PR à re-vérifier (doit être verte).

---

## Séance du 15/12/2026 (7) — TSK05 : 2e fix CI (uv sync --all-packages)

### Contexte

2e run CI sur la PR : `ModuleNotFoundError: No module named 'api'` au chargement du conftest.
Cause : `uv sync --locked` (racine `package = false`) n'installe pas les membres du workspace ;
le `--no-sync` des commandes suivantes bloquait leur installation dans le venv frais de la CI.
Reproduit localement avec un venv neuf.

### Actions réalisées

- Workflow : `uv sync --locked --all-packages` (installe les membres `api`, `worker`, …).
- Revalidé sur venv frais : compileall OK, pyflakes OK, 31 passed.
- Commit + push → resynchronisation de la PR.

### État en fin de séance

CI de la PR à re-vérifier.

---

## Séance du 15/12/2026 (8) — TSK05 validée (PR #1 mergée) + TSK06 : README v2

### Contexte

L'utilisateur confirme la CI verte et merge la PR dev→main (#1). Passage à TSK06
(documentation de l'environnement de développement local).

### Actions réalisées

- README réécrit pour la v2 : prérequis (navigateur seul suffit côté utilisateur ; uv, CLI WSL2,
  Docker optionnel), §Installation (`uv venv` + `uv sync --locked --all-packages`),
  §Développement local (`mistral dev`, Docker facultatif, `DATABASE_URL` alternatif),
  §Déploiement (`mistral deploy` par commit poussé, secrets onglet Secrets Studio),
  §Tests (`uv run --all-packages ...`), lien guide Windows 11.
- Résidus v1 retirés du README : `src/main.py`, `init_oauth.py`/token Gmail local (consentement
  via connecteur Gmail en phase 4), `QT_QPA_PLATFORM=offscreen`, lint `src`.
- Kanban : TSK04/TSK05 → **En revue**, TSK06 → **En cours** ; fiche TSK06 créée.

### Décisions clés

| # | Décision | Justification |
| --- | --- | --- |
| D1 | README documente `uv sync --locked --all-packages` + `uv run --all-packages` | conforme au workspace app et à la CI fixée en TSK05 |

### Blocages

Aucun.

### État en fin de séance

Commit + push sur `origin/dev`. **Prochaine tâche : TSK07** (alignement AGENTS.md/pyproject.toml
avec D1, lève B3).

---

## Séance du 15/12/2026 (9) — TSK07 : alignement AGENTS.md/pyproject avec D1 (B3 levé)

### Contexte

TSK06 faite (README v2). TSK07 : retirer l'UI Qt du périmètre (D1) dans la doc/outillage.
Note : l'utilisateur demande de ne **plus pousser que sur instruction explicite** — les
commits restent locaux.

### Actions réalisées

- `AGENTS.md` aligné : §Commandes (`uv sync --locked --all-packages`, `mistral dev`,
  `mistral deploy`, tests/compileall via `uv run --all-packages`), §Vérifications (plus de Qt
  offscreen), §CI (cibles `apps`/`packages`/`tests`, conforme au workflow TSK05).
- `installation/guide-installation-windows11.md` : commandes tests/lint mises à jour.
- Vérifié : `pyproject.toml`/`uv.lock` sans PySide6/pywinauto (déjà depuis TSK02) ; grep global
  clean (AGENTS.md, README, guide, CI, pyproject).
- `BLOCKERS.md` : **B3 levé** (validation utilisateur requise pour clôture définitive).
- Kanban : TSK07 → **En cours** ; fiche créée.

### Décisions clés

| # | Décision | Justification |
| --- | --- | --- |
| D1 | Alignement doc-only côté code déjà fait en TSK02 | le workspace app a remplacé le pyproject v1 |

### Blocages

B3 levé. Aucun ouvert.

### État en fin de séance

Commit **local uniquement** (pas de push, per instruction utilisateur). TSK07 en cours, en
attente de validation utilisateur.

---

## Séance du 15/12/2026 (10) — TSK08 : package contracts (modèles Pydantic + enveloppe meta)

### Contexte

TSK07 poussée (`ec324c5`). Début phase 2 (TSK08) : modèles Pydantic + enveloppe meta.

### Actions réalisées

- Package `packages/py/contracts` créé (pyproject uv_build, membre du workspace via
  `packages/py/*`) : `Meta` (run_id str, etape, agent, timestamp UTC), `MessageLu`,
  `MessageClasse` (categorie clé logique, urgence, message_id_rfc, empreinte SHA-256),
  `SyntheseSpam`/`SyntheseClassification`/`SyntheseEtape` (discriminator `agent`), `ResumeRun`,
  `RapportFinal`. Adapté de la v1 (`agent_contracts.py`) : agents spam+classification seulement
  (suppression hors périmètre D2), run_id en str (execution_id Studio).
- 8 tests unitaires (round-trip JSON, extra=forbid, patterns, discriminator, validateurs) :
  **8 passed** ; suite complète 39 passed ; pyflakes/compileall OK.
- `uv.lock` régénéré (membre contracts) ; cibles pytest CI + AGENTS.md mises à jour
  (`packages/py/contracts/tests`).
- Kanban : TSK08 → **En cours** ; fiche créée.

### Décisions clés

| # | Décision | Justification |
| --- | --- | --- |
| D1 | run_id en `str` (pas UUID) | en v2, run_id = execution_id Studio (chaîne), pas un UUID |
| D2 | Package dédié `contracts` dans `packages/py/` | contrats partagés api/worker, membre du workspace uv |

### Blocages

Aucun.

### État en fin de séance

Commit **local** (pas de push, per instruction). Prochaine tâche : **TSK09** (schémas JSON
stricts dynamiques depuis le registre de libellés).

---

## Séance du 15/12/2026 (11) — TSK09 : schémas JSON stricts dynamiques (TDD)

### Contexte

TSK08 committée localement. TSK09 : schémas stricts des agents, enums dynamiques depuis le
registre. **Méthodologie actée avec l'utilisateur : tests rédigés AVANT le code (TDD)**.

### Actions réalisées

- Tests écrits d'abord (`test_schemas.py`, 6 tests : structure strict, enums registre,
  enums dynamiques, pas de nom physique, agent inconnu, $defs nettoyés) → collection en échec
  (module inexistant), puis `schemas.py` implémenté → **14 passed** (8+6), suite complète
  **45 passed**, pyflakes/compileall OK.
- `contracts/schemas.py` : `schema_agent_strict(agent, cles_registre)` (format `json_schema`
  strict, payload sans meta/agent, enums statut/categorie/urgence injectés depuis les clés
  logiques du registre).
- Kanban : TSK09 → **En cours** ; fiche créée.

### Décisions clés

| # | Décision | Justification |
| --- | --- | --- |
| D1 | TDD (tests avant code) pour les prochaines tâches | demande explicite de l'utilisateur, conforme à AGENTS.md §Implémentation |

### Blocages

Aucun.

### État en fin de séance

Commit **local** (fb3d349 TSK08 + commit TSK09, pas de push). Prochaine tâche : **TSK10**
(validation C1–C6 + empreintes + TU).

---

## Séance du 15/12/2026 (12) — TSK10 : validation C1–C6 + empreintes (TDD)

### Contexte

TSK08/TSK09 committées localement. TSK10 : validation programmatique C1–C6, extraction JSON,
normalisation NFC, empreintes SHA-256, recalcul C6.

### Actions réalisées

- **TDD** : 17 tests écrits avant le code (rouge à la collection, vert après).
- Package `packages/py/validation` : `valider_synthese` (C1–C6 format), `collecter_ids_reels`
  (args+résultats outils), `extraire_json`, `normaliser_texte`/`normaliser_message_id_rfc` (NFC),
  `empreinte_sha256`, `recalculer_c6` via Protocol `LecteurMessages` (recalcul depuis lecture
  réelle, rejet si écart, avant écriture — connecteur Gmail en phase 4).
- Suite : **62 passed** ; pyflakes/compileall OK. `uv.lock` : membre `validation` +
  `contracts = { workspace = true }` (collision avec le package PyPI « contracts »).
- CI/AGENTS.md : pytest inclut `packages/py/validation/tests`.
- Kanban : TSK10 → **En cours** ; fiche créée.

### Décisions clés

| # | Décision | Justification |
| --- | --- | --- |
| D1 | Recalcul C6 via Protocol `LecteurMessages` mockable | le connecteur Gmail n'existe qu'en phase 4 ; testable unitairement |

### Blocages

Aucun.

### État en fin de séance

3 commits locaux non poussés (TSK08 fb3d349, TSK09 6feae0b, TSK10). **Phase 2 terminée** côté
implémentation (TSK08–TSK10). Prochaine : **TSK11** (schéma Postgres + seed, phase 3).

---

## Séance du 15/12/2026 (13) — TSK11 : schéma Postgres + seed (TDD)

### Contexte

TSK08–TSK10 poussés (`4b6e321`). TSK11 : schéma Postgres + seed embarqué. Libellés initials
fournis par l'utilisateur.

### Actions réalisées

- **TDD** : 6 tests d'abord (`test_app_seed.py`, SQLite in-memory) → modèles/seed/migration ensuite.
- `config/labels.yaml` (7 libellés, préfixe Agent/, NFC) + `config/settings.yaml`
  (retention_runs_jours=90).
- `db/models/gmailagent.py` : 7 tables (libelles, settings, config_history, runs, checkpoints,
  rapports, metriques), FK vers runs. Migration alembic `0001_gmailagent_app_tables`.
- `db/seed.py` : seed idempotent (insert-only) depuis config/.
- Suite CI **68 passed** ; pyflakes/compileall OK ; pyyaml ajouté au package db ; cible CI ajoutée.
- Kanban : TSK11 → **En cours** ; fiche créée.

### Décisions clés

| # | Décision | Justification |
| --- | --- | --- |
| D1 | Tests PG-only du scaffolding exclus des cibles CI | nécessitent une vraie Postgres ; non liés à TSK11 |

### Blocages

Aucun.

### État en fin de séance

Commit local (TSK11), non poussé. Prochaine tâche : **TSK12** (résolution runtime des
libellés clé → labelId via list_labels).

---

## Séance du 15/12/2026 (14) — TSK14 en revue (connecteur gmail déjà authentifié) + TSK15 couche outils (TDD)

### Contexte

Vérification TSK14 via MCP : connecteur `gmail` actif et authentifié (consentement déjà fait),
15 outils exposés (allow-list présent). TSK14 → En revue. Ordre révisé acté : TSK15 avant
TSK12 (TSK12 consomme list_labels/create_label de la couche outils) — dépendance #TSK15 ajoutée
sur TSK12 dans le kanban.

### Actions réalisées

- **TDD** TSK15 : 7 tests d'abord (mock `FauxConnecteur`) puis `apps/worker/src/worker/tools.py`
  (`OutilsGmail` : allow-list 5 outils, requête `search_threads` imposée `in:unread` D54,
  dry-run journalisé sans exécution règle E, plafond anti-boucle 500, cache list_labels par run).
- 7 tests passés ; suite **75 passed** ; pyflakes OK.
- Kanban : TSK14 → En revue, TSK15 → En cours ; fiche TSK15 créée.

### Décisions clés

| # | Décision | Justification |
| --- | --- | --- |
| D1 | TSK15 avant TSK12 | TSK12 consomme list_labels/create_label fournis par la couche outils |

### Blocages

Aucun.

### État en fin de séance

2 commits locaux non poussés (TSK11 6b964d7, TSK15). Prochaine tâche : **TSK12** (résolution
runtime des libellés via la couche outils).

---

## Séance du 15/12/2026 (15) — TSK12 : résolution runtime des libellés (TDD)

### Contexte

TSK15 faite (1487472, local). TSK12 : clé logique → labelId via list_labels, cache par run,
création si absent, NFC (D6).

### Actions réalisées

- **TDD** : 7 tests d'abord (`FauxListage`) puis package `packages/py/labels` :
  `ResolveurLibelles` (cache par run, création si absent, NFC à la lecture, SPAM/INBOX en dur,
  validation préfixe `Agent/`).
- 7 tests passés ; suite **82 passed** ; pyflakes/compileall OK ; cible CI `packages/py/labels/tests`.
- Kanban : TSK12 → En cours, dép. #TSK15 ajoutée ; fiche créée.

### Blocages

Aucun.

### État en fin de séance

3 commits locaux non poussés (TSK11 6b964d7, TSK15 1487472, TSK12). Prochaine : **TSK13**
(API/UI admin de configuration).

---

## Séance du 15/12/2026 (16) — TSK13 : API admin de configuration (TDD) + push de tous les commits

### Contexte

TSK11/TSK12/TSK15 passées en En revue (implémentation+tests faits). TSK13 : API admin
(libellés/settings + historique + migration). L'utilisateur demande de pousser tous les
changements à la fin.

### Actions réalisées

- **TDD** TSK13 : 5 tests d'abord (`test_admin.py`) puis service `api/admin/service.py` +
  routes `api/routers/api/admin/route.py` (groupe `admin`, caller requis → 401 sans session).
  CRUD libelles/settings avec écriture `config_history`, endpoint migrer (update_label Gmail +
  table + historique), `response_model` typés (test_routes du scaffolding).
- Suite complète **87 passed** ; pyflakes/compileall OK.
- Push de tous les commits locaux sur `origin/dev` (TSK11, TSK15, TSK12, TSK13).
- Kanban : TSK11/TSK12/TSK15 → En revue, TSK13 → En cours ; fiches créées.

### Décisions clés

| # | Décision | Justification |
| --- | --- | --- |
| D1 | Groupe de routes `admin` avec `dependencies` caller-requis | auth plateforme (gateway), fail-closed du file-based routing |

### Blocages

Aucun.

### État en fin de séance

Tout est poussé sur `origin/dev`. Phase 3 terminée côté implémentation (TSK11–TSK13).
Prochaine : **TSK16** (définitions des agents managés, phase 5).

---

## Séance du 15/12/2026 (17) — TSK16 : définitions des agents managés (TDD)

### Contexte

TSK13 poussée (`b3370f4`). TSK16 : prompts versionnés + sortie strict + enums dynamiques + deploy.

### Actions réalisées

- **TDD** : 5 tests d'abord (`agents_def/tests/test_definitions.py`) puis package
  `agents-def` : prompts `spam.md`/`classification.md` (v1 adaptés v2), `lister_agents()` avec
  schéma strict (TSK09) + enums dynamiques depuis `config/labels.yaml` + `output_model`.
- Projet agent `agents/` (hors workspace, path dep) : `spam.py`/`classification.py` instanciant
  `agents.Agent` (SDK `mistralai-agents>=1.1`, `output_type=classe Pydantic`,
  `connectors=[agents.connector("gmail")]`) — chargement vérifié. Capability `backend/agents`
  ajoutée à l'app (module `apps/agent`).
- Suite **92 passed** ; pyflakes/compileall OK ; CI cible agents_def.
- **Report** : `mistral agents deploy` refuse dans le repo app (détecte mistral.json kind=app) →
  déploiement effectif des 2 agents managés reporté à TSK17 (clone standalone du projet agents/).

### Décisions clés

| # | Décision | Justification |
| --- | --- | --- |
| D1 | Définitions dans package `agents-def` + projet `agents/` séparé | versionné avec le code (D4) ; le CLI agents exige un projet hors app |

### Blocages

Aucun.

### État en fin de séance

Commit local (TSK16), non poussé. Prochaine : **TSK17** (intégration agents dans le worker +
deploy effectif).

---

## Séance du 15/12/2026 (18) — TSK17 : intégration agents dans le worker (TDD)

### Contexte

TSK16 committée localement (b6463a9). TSK17 : appels agents depuis le worker, sessions one-shot +
cancel, retry backoff.

### Actions réalisées

- **TDD** : 4 tests d'abord (`test_agents_client.py`, mocks) puis
  `apps/worker/src/worker/agents_client.py` : `executer_synthese()` (session one-shot, `cancel()`
  en finally même en erreur, retry 3x backoff exponentiel+jitter base 2 s sur 429/5xx, parsing
  JSON + validation C1–C6), Protocols `ServiceAgents`/`SessionAgent` mockables, sleep injectable.
- Dépendances worker += contracts, validation (+ sources workspace root).
- Suite **96 passed** ; pyflakes OK.
- Kanban : TSK15/TSK16 → En revue, TSK17 → En cours ; fiche créée.

### Blocages

Aucun. Deploy effectif des agents toujours reporté (clone standalone de agents/).

### État en fin de séance

Commit local (TSK17), non poussé. Prochaine : **TSK18** (workflow du run de tri, phase 6).

---

## Séance du 15/12/2026 (19) — TSK18 : workflow du run de tri, étapes 0–6 (TDD)

### Contexte

TSK16/TSK17 committées localement. TSK18 : workflow durable du run de tri.

### Actions réalisées

- **TDD** : 3 tests d'abord (`test_run_tri.py`, mocks + SQLite) puis
  `apps/worker/src/worker/run_tri.py` : `orchestrer_run()` étapes 0–6, checkpoints Postgres,
  run/rapport/métriques persistés, écritures libellés (dry-run journalisé règle E), rejets
  C1–C6 → `echec_technique`/`echec_partiel`. Protocols injectables (Outils/Appels/Resolveur).
- Suite **99 passed** ; pyflakes/compileall OK. Kanban nettoyé (doublons supprimés).
- Kanban : TSK10/TSK15/TSK17 → En revue, TSK18 → En cours ; fiche créée.

### Blocages

Aucun.

### État en fin de séance

3 commits locaux non poussés (TSK16 b6463a9, TSK17 4dbb77a, TSK18). Prochaine : **TSK19**
(écritures de libellés étapes 2 et 4) ou TSK20.

---

## Séance du 15/12/2026 (20) — TSK19 : écritures de libellés idempotentes (TDD)

### Contexte

TSK18 faite (3074ed9, local). TSK19 : idempotence des écritures + mode reel. Kanban : règle
« dépendances en revue » ignorée temporairement (passage en revue groupé à la recette réelle,
instruction utilisateur).

### Actions réalisées

- **TDD** : 3 tests d'abord (`test_ecritures_libelles.py`) puis idempotence dans
  `_ecrire_libelles` (`run_tri.py`) : lecture des labelIds actuels via `get_message`, seuls les
  manquants écrits (D11). mode reel exécuté, dry-run journalisé (règle E).
- Suite **102 passed** ; pyflakes OK. Fiche TSK19 créée.

### État en fin de séance

4 commits locaux non poussés (TSK16 b6463a9, TSK17 4dbb77a, TSK18 3074ed9, TSK19). Prochaine :
**TSK20** (interruption propre et reprise) pour finir la phase 6.

---

## Séance du 15/12/2026 (21) — TSK20 : interruption propre + reprise (TDD), puis push groupé

### Contexte

TSK19 faite (c17edcd, local). TSK20 pour clôturer la phase 6, puis push de tous les commits
locaux (instruction utilisateur).

### Actions réalisées

- **TDD** : 2 tests d'abord (reprise depuis checkpoint, interruptre_run) puis dans
  `run_tri.py` : `orchestrer_run` reprend après le dernier checkpoint (étape spam non rejouée),
  `interrompre_run` (cancel/terminate, D11).
- Suite **104 passed** ; pyflakes OK. Fiche TSK20 créée.
- **Push groupé** de tous les commits locaux sur `origin/dev` : TSK16 (b6463a9), TSK17
  (4dbb77a), TSK18 (3074ed9), TSK19 (c17edcd), TSK20.

### État en fin de séance

Phase 6 (TSK18–TSK20) terminée côté implémentation, tout poussé. Prochaine phase 7 : **TSK21**
(API runs/rapports + métriques).

---

## Séance du 15/12/2026 (22) — TSK21 : API runs/rapports (TDD)

### Contexte

Phase 6 poussée (205be87). TSK21 (phase 7) : API runs/rapports + métriques.

### Actions réalisées

- **TDD** : 5 tests d'abord (`test_runs.py`) puis `api/runs/service.py` (lister/get rapport/
  lancer run mode validé + annuler) + routes `api/routers/api/runs/route.py` (groupe authentifié,
  response_model typés) : GET /api/runs, GET /api/runs/{id}/rapport, POST /api/runs,
  POST /api/runs/{id}/cancel.
- Suite **109 passed** ; pyflakes OK. Fiche TSK21 créée.

### État en fin de séance

Commit local TSK21, non poussé. Prochaine : **TSK22** (frontend supervision) ou push groupé.

---

## Séance du 15/12/2026 (23) — TSK22 : frontend supervision des runs (TDD front)

### Contexte

TSK21 fait (39979d2, local). TSK22 : pages de supervision (phase 8).

### Actions réalisées

- **TDD** : 6 tests d'abord (`apps/web/src/runs/api.test.ts`, bun test + fetch mocké) puis
  `runs/api.ts` (listerRuns/getRapport/lancerRun/annulerRun via /api).
- Pages tanstack-start : `/runs/` (liste + formulaire mode + annuler) et `/runs/$runId`
  (détail rapport + annuler).
- 6 tests front passés ; `bun run build` OK. Le test `root-screens.test.tsx` en échec est
  **pré-existant** (vérifié sur commit antérieur via stash).
- Fiche TSK22 créée.

### État en fin de séance

2 commits locaux non poussés (TSK21 39979d2, TSK22). Prochaine : **TSK23** (page admin) ou push groupé.

---

## Séance du 15/12/2026 (24) — TSK23 : page admin frontend (TDD) + push groupé phase 7-8

### Contexte

TSK21/TSK22 faits localement. TSK23 pour clôturer le frontend (phase 8), puis push de tous les
commits locaux (instruction utilisateur).

### Actions réalisées

- **TDD** : 6 tests d'abord (`admin/api.test.ts`) puis `admin/api.ts` + page `routes/admin.tsx`
  (édition libellés, migration, settings, historique — via l'API admin TSK13).
- 12 tests front passés ; build OK ; suite back **109 passed**.
- **Push groupé** sur `origin/dev` : TSK21 (39979d2), TSK22 (14f1738), TSK23.

### État en fin de séance

Phase 7–8 (TSK21–TSK23) terminées et poussées. Prochaine phase 9 : **TSK24** (triggers/schedules).

---

## Séance du 15/12/2026 (25) — TSK24 : workflow run-tri + déploiement + schedule (en cours)

### Contexte

Phase 8 poussée (f84130a). TSK24 (phase 9) : schedule cron du run de tri. Vérification
préalable : worker actif mais aucun workflow de l'app enregistré → workflow `run-tri` à créer.

### Actions réalisées

- **TDD** : 2 tests d'abord (découverte `run-tri`, délégation activité) puis
  `worker/workflows/run_tri.py` (`@workflow.define(name="run-tri")`, activité → orchestrer_run).
- Suite **111 passed** ; pyflakes OK. Fiche TSK24 créée.
- Push + `mistral deploy` + création du schedule cron : en cours au moment du log.

### État en fin de séance

À compléter après deploy/schedule.

---

## Séance du 15/12/2026 (26) — TSK24 terminée : workflow run-tri déployé + schedule cron

### Actions réalisées

- Workflow `run-tri` déployé et enregistré (vérifié via API workflows). Fix : erreur sandbox
  Temporal (`RestrictedWorkflowAccessError` sur pathlib) → imports lourds déplacés dans le corps
  de l'activité ; redéploiement OK (worker/api/web/agent tous déployés).
- Schedule cron créé (MCP) : `0 7 * * *` UTC, input `{mode: "dry-run"}`, `overlap=1` (skip si
  run en cours), id `a3df42f0…`, next run 2026-12-16T07:00:00Z. Déclenchement manuel déjà OK
  (API/UI).
- Push `3b93fd5` (fix sandbox) sur `origin/dev`.

### État en fin de séance

**Phase 9 en cours** : TSK24 faite ; reste TSK25 (purge planifiée), TSK26 (observabilité).

---

## Séance du 15/12/2026 (27) — TSK24 : schedule cron mis en pause (décision utilisateur)

Le schedule `a3df42f0…` (run-tri, `0 7 * * *` UTC, dry-run) est créé mais **mis en pause**
(`paused: true`) sur demande de l'utilisateur — pas de déclenchement automatique pour l'instant.
Réactivation via `resume_workflow_schedule` quand souhaité.

---

## Séance du 15/12/2026 (28) — TSK25 (phase 9) : workflow de purge implémenté (TDD), commit local

### Actions réalisées

- **TDD** : 4 tests d'abord dans `apps/worker/tests/test_purge.py` (purge des runs terminés
  hors rétention en conservant métriques et lignes `runs`, purge de `config_history`, découverte
  du workflow `purge`, délégation de l'activité).
- Implémentation : `apps/worker/src/worker/purge.py` (`purger`, rétention
  `retention_runs_jours` lue dans `settings`, défaut 90 j ; historique 365 j) +
  `apps/worker/src/worker/workflows/purge.py` (workflow `purge`, sandbox-safe).
- Suite complète **115 passed**, pyflakes OK. Kanban : TSK25 → En cours. Fiche TSK25 créée.
- Schedule cron hebdomadaire **non créé** : le workflow `purge` n'est pas encore enregistré
  côté Studio (`list_workflows` → seul `run-tri`), le code n'étant pas poussé. À créer
  (`0 3 * * 0` UTC, déploiement worker) puis **mettre en pause** après le push de fin de
  phase 9 + redéploiement.
- Commit **local uniquement** (pas de push, instruction utilisateur : push en fin de phase 9).

### État en fin de séance

**Phase 9** : TSK24 et TSK25 faites (non poussées pour TSK25) ; reste TSK26 (observabilité).

---

## Séance du 15/12/2026 (29) — TSK26 (phase 9) : observabilité, implémentation TDD, commit local

### Actions réalisées

- **Vérification plateforme (B6)** : doc Mistral — envoi de traces OK avec une simple clé API
  (tout plan, compte pro individuel inclus) ; lecture Studio (Trace Explorer, `/v1/observability/*`)
  = org Enterprise + rôle. Décision actée : vérification B6 **côté client** uniquement,
  `OBSERVABILITY_READ_ENABLED` reste `false`, rétention 30 j natif confirmée.
- **TDD redaction** : test dans `tests/test_observability_config.py` (span avec email + bearer
  exporté via `RedactingSpanExporter` → `[REDACTED]`, attributs sûrs intacts).
- **TDD métriques par run via l'API (D5)** : `lister_runs` joint `metriques`, `RunOut.metriques`
  = `{duree_s, tokens_entree, tokens_sortie, tokens_cache} | null` ; test dans `test_runs.py`.
- **TDD durée réelle** : `orchestrer_run` persiste `duree_s = termine_a - demarre_a` (au lieu
  de 0.0) ; test dans `test_run_tri.py`. Tokens restant à 0 tant que le service agents réel
  n'expose pas l'`usage` (agents managés non déployés).
- Suite complète **118 passed**, pyflakes OK (périmètre CI). Kanban : TSK26 → En cours.
  Fiche TSK26 créée. Commit **local uniquement** (push de fin de phase 9).

### État en fin de séance

**Phase 9 terminée** (TSK24 poussée ; TSK25 + TSK26 en commits locaux). Push de fin de phase 9
et création du schedule `purge` (puis mise en pause) restent à faire sur instruction.

---

## Séance du 15/12/2026 (30) — Clôture phase 9 : push, redéploiement, schedule purge créé puis en pause

### Actions réalisées

- Push `bfd351d` + `3e8c0c0` sur `origin/dev` (`21b574d..3e8c0c0`) sur instruction utilisateur.
- `mistral deploy` OK : worker `github-moanova-gmailagentv2-worker` redéployé sur `3e8c0c0` ;
  workflow `purge` bien enregistré (vérifié via `list_workflows`). Avertissement connu
  `OTEL_METRICS_ENDPOINT`/`WORKFLOWS_BASE_URL` laissés vides volontairement.
- Schedule cron `purge` créé via MCP : `0 3 * * 0` UTC, input `{retention_historique_jours: 365}`,
  id `45356413761d57fd9f83ec84ec58a091f65ef5f62548500e968678db1f83d4b4`, **mis en pause**
  aussitôt (`paused: true`, prochaine exécution prévue 2026-12-20T03:00:00Z).
- Fiche TSK25 mise à jour.

### État en fin de séance

**Phase 9 terminée et poussée.** Prochaine phase : 10 (TSK27 plan de tests + TU/TI, TSK28 recette).

---

## Séance du 15/12/2026 (31) — TSK27 (phase 10) : plan de tests + critères d'acceptation, commit local

### Actions réalisées

- Rejeu complet de la suite (15/12/2026) : **118 passed** (périmètre CI pytest), 177 avec
  cli/env/utils/agent ; pyflakes OK ; `bun test` 54/62 (8 échecs préexistants du scaffolding
  root-screens/setup, code métier runs+admin 12/12) ; `bun run build` OK.
- `tests/plan_tests.md` rédigé : recensement réel par fichier + matrice de couverture
  transverse (dry-run/règle E, C1–C6, interruption/reprise, purge, idempotence, redaction B6,
  métriques D5) + commandes de qualité. Aucun trou de couverture révélé.
- `docs/test/acceptation.md` rédigé : adapté de la v1, critères de sortie par phase 1–10 +
  transverses v2, états de validation.
- Kanban : TSK27 → En cours. Fiche TSK27 créée. Commit **local** (push sur instruction explicite).

### État en fin de séance

**Phase 10** : TSK27 faite (commit local) ; reste TSK28 (recette en conditions réelles).

---

## Séance du 15/12/2026 (32) — TSK29 (phase 10) : guide utilisateur minimal dans le README, commit local

Demande utilisateur : premier projet d'app Studio, besoin d'un guide minimal (environnement
Studio, UI du projet, commandes de tests unitaires). TSK29 créée directement en En cours.

### Actions réalisées

- README : nouvelle section « Guide utilisateur — Studio et l'UI du projet » (environnement
  Studio et modules, console builds/logs/Secrets, URL de production ; pages `/runs/`,
  `/runs/<run_id>`, `/admin` ; commandes pytest/pyflakes/bun avec renvoi vers
  `tests/plan_tests.md`).
- Kanban : TSK29 ajoutée (phase 10, En cours). Fiche TSK29 créée. Commit **local** (règle :
  push uniquement sur instruction explicite).

### État en fin de séance

TSK29 faite ; TSK28 (recette en conditions réelles) reste la dernière tâche ouverte.

---

## Séance du 15/12/2026 (33) — Correctif bloquant TSK28 : `db.engine.session` manquant (ImportError en prod)

### Problème constaté
Lancement dry-run depuis l'UI bloqué sur « Chargement... » ; logs API : `ImportError: cannot
import name 'session' from 'db.engine'` (`api/runs/service.py:15`, `get_session`) → chaque
requête `/api/runs*` en 500. Même import dans `workflows/run_tri.py` et `admin/service.py`.
Le worker est sain (workflows `run-tri` + `purge` enregistrés).

### Correctif (TDD)
- Tests d'abord dans `packages/py/db/tests/test_db_engine.py` : normalisation d'URL vers le
  driver sync psycopg, `session()` yield un `sqlmodel.Session` sans connexion, moteur sync
  lazy + reset au disposal.
- `db/engine.py` : `get_sync_engine()` (psycopg, pool par défaut — `InstrumentedPool` est
  async-only) + `session()` (context manager) + disposal sync dans `dispose_engine()`.
- Dépendance `psycopg[binary]>=3` ajoutée à `packages/py/db` + `uv.lock` commité avec.
- 11 nouveaux tests OK (4 erreurs readiness préexistantes hors périmètre CI) ; suite CI
  **118 passed** ; pyflakes OK (périmètre CI).

### État en fin de séance

Commit **local**. Push + `mistral deploy` nécessaires pour débloquer la recette TSK28.

## Séance du 15/12/2026 (34) — Correctif suite : session() est une fabrique de Session, pas un context manager

Retour logs après 1er redéploiement : `AttributeError: '_GeneratorContextManager' object has no
attribute 'exec'` dans `lister_runs` — les dépendances FastAPI font `return prod_session()`.
`session()` renvoie donc directement un `sqlmodel.Session` (qui reste un context manager, donc
`with prod_session()` marche aussi). Test ajouté. Suite CI 118 passed, pyflakes OK.

## Séance du 15/12/2026 (35) — Correctif : paramètre ssl asyncpg → sslmode psycopg dans _to_sync_url

Retour logs : `invalid connection option "ssl"` (l'URL Postgres managée porte `?ssl=require`,
paramètre asyncpg ; libpq/psycopg exige `sslmode`). `_to_sync_url` renomme désormais le paramètre
(tests ajoutés). 14 tests sync OK, suite CI 118 passed, pyflakes OK.

## Séance du 15/12/2026 (36) — Branchement du lanceur workflows (NotImplementedError levé en prod)

`POST /api/runs` levait `NotImplementedError` (`get_lanceur`). Implémentation TDD :
- `LanceurWorkflows` (`api/runs/service.py`) : `lancer()` démarre une exécution `run-tri` via le
  SDK (`client.workflows.execute_workflow_async`, `execution_id = run_id`,
  `deployment_name = WORKFLOWS_DEPLOYMENT_NAME`) ; `annuler()` annule l'exécution
  (`client.workflows.executions.cancel_workflow_execution_async`). `get_lanceur()` lit
  `env.workflows.deployment_name`.
- `POST /runs/{id}/cancel` branche le lanceur : statut Postgres « annulé » + cancel best-effort
  de l'exécution plateforme.
- 4 tests ajoutés (démarrage, cancel, lecture de WORKFLOWS_DEPLOYMENT_NAME, cancel via endpoint) ;
  suite CI **121 passed**, pyflakes OK. Push + deploy faits sur instruction utilisateur.

## Séance du 15/12/2026 (37) — Recette TSK28 : bug AttributeError 'executer' corrigé (TDD)

Run dry-run réel : l'exécution `run-tri` démarrait (le 401 était levé par le redéploiement) puis
échouait dans l'activité : `AttributeError: 'AppelsAgents' object has no attribute 'executer'`
(`run_tri.py:105` appelle une méthode que la classe n'avait pas ; les tests passaient grâce au
faux duck-typé). Ajout de `AppelsAgents.executer()` déléguant à `executer_synthese` + test.
Suite CI **122 passed**, pyflakes OK. Commit local.

**Blocage suivant identifié** : en prod, `_construire_deps` passe `service=None` à `AppelsAgents` —
le vrai service d'appel des agents managés n'a jamais été implémenté, et les agents
spam/classification du projet standalone `agents/` n'ont pas été déployés (seul l'agent générique
`apps/agent` est enregistré).

## Séance du 15/12/2026 (38) — TSK30 créée : branchement des agents managés spam/classification

Créée directement en En cours (bloqueur recette TSK28). Fiche TSK30 rédigée avec la répartition :
code/TDD/env/commits/déploiement app = moi (avec feu verts) ; utilisateur = feu verts +
confirmation du rattachement du connecteur Gmail aux agents déployés.

---

## Séance du 15/12/2026 (39) — Fin de séance : recette TSK28 en pause, kanban réorganisé, push final

### Travaux de la séance

- Diagnostic recette TSK28 (dry-run réel) : 401 « Invalid API Key » → secret `MISTRAL_API_KEY`
  rechargé par redéploiement (les secrets sont injectés au démarrage des modules, pas à chaud) ;
  `db.engine` : moteur sync psycopg + `session()` + renommage `ssl`→`sslmode` (3 correctifs) ;
  lanceur workflows branché (`LanceurWorkflows`, POST /api/runs démarre `run-tri`) ; bug
  `AppelsAgents.executer()` corrigé (TDD, suite CI 122 passed).
- **TSK30 créée** (bloqueur recette) : déploiement des agents managés spam/classification +
  `ServiceAgents` prod du worker.
- Kanban : TSK28 passée de « À faire » en « En revue » (validation en batch quand l'app sera
  testable en conditions réelles, per demande utilisateur).

### État en fin de séance

Commits locaux poussés. **Prochaine séance** : TSK30 — déployer le projet `agents/` (clone
standalone, feu vert utilisateur requis), implémenter le `ServiceAgents` prod (TDD), puis
relancer le dry-run réel (TSK28).

---

## Séance du 16/12/2026 — Kanban à jour + TSK30 étape 1 : agents managés déployés

### Contexte

Vérification du kanban demandée : 16 tâches implémentées+testées étaient restées en « En cours ».
Correction des descriptions TSK16/TSK30 (déploiement agents en monorepo, aucun second dépôt
GitHub — doc Mistral « Deploy your agent » : « The project is inside a repository you already
have, such as a monorepo »). Puis étape 1 de TSK30 (déploiement des agents managés).

### Actions réalisées

- Kanban : 16 tâches (TSK06–TSK09, TSK13, TSK18–TSK27, TSK29) passées en « En revue », historiques
  des fiches mises à jour ; TSK30 seule en « En cours ». Commit `50dd17e` (local).
- TSK30 étape 1 : le sous-projet `agents/` a été rendu autonome car `agents deploy` build le
  working directory `agents/` seul (vérifié : `uv sync --frozen` échoue hors du repo à cause des
  path deps externes) — `packages/py/contracts` → `agents/contracts` (reste membre du workspace
  racine), `packages/py/agents_def` → `agents/agents_def`, `config/` embarqué en copie
  (`agents/config/`, test de synchro `tests/test_agents_config_sync.py`), Dockerfile autonome,
  `.python-version` 3.12, entrypoint `[tool.mistralai.agents]`. CI/AGENTS.md/plan_tests : chemins
  de tests mis à jour, `compileall` élargi à `agents`. Suite CI : **124 passed**, pyflakes OK.
  Commits poussés sur `dev` : `0b65be4`, `d18c1a0`, `316a181`, `19f34ec` (feu vert étape 1).
- Déploiement (depuis un clone `/tmp/agents-clone` avec `mistral.json` masqué localement, CWD
  `agents/`, `mistral agents deploy . --yes`) : **spam** `01a27f4d-df08-7281-8cae-df31ea48076a`
  live en 11 s, **classification** `01a27f4f-4092-74b0-a483-3739826268bc` live en 1 m08 s
  (vérifié `agents list` : running ; MCP `get_agent` : rollout succeeded). Repository
  https://github.com/Moanova/gmailAgentV2, working directory `agents`.
- Fiches TSK16/TSK30 corrigées (monorepo, pas de second dépôt), fiche TSK30 : étape 1 cochée.

### Décisions clés

| # | Décision | Justification |
| --- | --- | --- |
| D1 | Pas de second dépôt GitHub : déploiement agents en monorepo (`agents deploy .` depuis `agents/`) | Doc Mistral « Deploy your agent » (monorepo supporté) ; confirmé par le deploy (working directory `agents`) |
| D2 | `agents/` rendu autonome (contracts + agents_def + config embarqués) | Le build Docker du working directory `agents/` seul exige un projet sans path deps externes (échec uv sync sinon) |
| D3 | Copie embarquée `agents/config/` + test de synchro avec `config/` | Le seed de l'app lit `config/` à la racine ; l'agent lit la copie embarquée |

### Blocages

Aucun. Note : l'entrypoint `agents/pyproject.toml` est positionné sur `classification:agent`
(dernier deploy) — remettre `spam:agent` pour redéployer spam.

### État en fin de séance

TSK30 étape 1 terminée (agents live). Reste : étape 8 (utilisateur : confirmer le rattachement du
connecteur Gmail aux deux agents dans Studio), puis étapes 2–6 (env IDs, TDD `ServiceAgents`,
branchement `_construire_deps`, push + `mistral deploy` + dry-run réel TSK28). Fiche TSK30 et
SESSIONS.md commités localement.

---

## Séance du 16/12/2026 (2) — TSK30 étapes 2–5 : ServiceAgents prod (TDD) branché

### Contexte

Étape 1 faite (agents `spam`/`classification` déployés et live). L'utilisateur a renseigné
`AGENT_SPAM_ID` / `AGENT_CLASSIFICATION_ID` dans Studio (module worker).

### Actions réalisées

- **TDD** : `apps/worker/tests/test_service_agents_prod.py` (9 tests) — fake SDK agents
  (`Agent.load_from(agent_id=...)`, `create_session`, `run` → texte du tour, `cancel`), mapping
  nom → agent id lu depuis env, traduction 429/5xx en `ErreurTemporaire` (retry géré par
  `AppelsAgents`), 4xx relancé tel quel.
- Implémentation : `apps/worker/src/worker/service_agents.py` (`ServiceAgentsProd`,
  `service_agents_prod_depuis_env`), env `packages/py/env/src/env/managed_agents.py`
  (`AGENT_SPAM_ID`, `AGENT_CLASSIFICATION_ID`), dépendance `mistralai-agents>=1.1` ajoutée au
  worker + `uv.lock` régénéré, branchement dans `_construire_deps` (`run_tri.py` : `service=None`
  → `service_agents_prod_depuis_env()`).
- Vérifications : compileall OK, pyflakes OK, suite CI **133 passed**.
- Fiche TSK30 : étapes 2–5 cochées. Commit local (push sur instruction, étape 6).

### État en fin de séance

TSK30 étapes 1–5 terminées. Reste étape 6 : push + `mistral deploy` (redémarrage du worker pour
prendre les env en compte) + relance du dry-run réel (débloque la recette TSK28).

---

## Séance du 16/12/2026 (3) — TSK30 étape 6 : push + deploy OK

Push `39fef7d` + `7a553f7` sur `origin/dev` (feu vert utilisateur) puis `mistral deploy` OK :
worker `github-moanova-gmailagentv2-worker` actif sur le commit `7a553f7`, agents managés
`spam` (`01a27f4d-…`) et `classification` (`01a27f4f-…`) toujours live (1 worker chacun).
Reste : dry-run réel lancé depuis l'UI du projet par l'utilisateur (TSK28).

---

## Séance du 16/12/2026 (4) — TSK30 recette dry-run : correctifs SDK agents, blocage connecteur

### Diagnostic

Dry-run `run-tri` en prod, itérations : (1) `MISTRAL_API_KEY` manquante côté worker → lu via
`MISTRAL_SA_TOKEN_PATH` (nom réservé sur worker hardened) et passée explicitement au SDK
(`6f0ee90`) ; (2) `Session.run/cancel/create_session` sont async → pont sync via thread dédié
(`bb75ade`) ; (3) `create_session` deprecated → `start_session()` (`7802622`, déployé).
Test direct depuis le bac à sable : `start_session` + `run` + `cancel` vers l'agent `spam` OK
(réponse JSON strict conforme). Depuis le worker hardened : 502 « Workflow start failed » au
POST /v2/agents/sessions — le workflow de session de l'agent ne démarre pas, cause probable :
connecteur Gmail non rattaché aux agents déployés (étape 8, action Studio utilisateur).
Suite CI : 135 passed. Commits poussés : `6f0ee90`, `bb75ade`, `ab090e6`, `7802622`.

---

## Séance du 16/12/2026 (5) — TSK30 recette : le 502 vient du démarrage de la session agent (connecteur gmail)

`run-tri` passé en `on_behalf_of=True` (`f71e611`, déployé) + `agents.Client` sur le transport OBO du
workflow (`e0e8c6f`). Toujours 502 « Workflow start failed » au POST /v2/agents/sessions depuis le
worker. Test bac à sable : `start_session` OK et run simple OK, mais un run qui appelle le
connecteur gmail **bloque > 300 s** → le workflow de session de l'agent démarre mais coince sur
l'autorisation OAuth du connecteur gmail pour l'agent (pas de consentement au niveau agent).
Piste : Studio → Managed Agents → sessions de `spam`/`classification` : chercher une session en
attente d'autorisation (auth_url) et la valider. Suite CI : 137 passed.

---

## Séance du 16/12/2026 (6) — TSK30 : agents v2 non-hardened, anciens déploiements non supprimables

- Agents redéployés non-hardened sous nouveaux noms (déploiements hardened créés par CLI non
  supprimables : 409 « not a managed deployment » même sans pins — limitation produit) :
  `spam-v2` = `01a28013-2f5c-761e-badf-89d16913967e`, `classification-v2` =
  `01a28010-802f-76a3-9256-62c7a1465bc2`. Rollout unhealthy faute de pin SA runtime sur les
  nouveaux déploiements (à ajouter dans Studio). Agents spam/classification utilisent désormais
  le credential gmail partagé via `AGENT_GMAIL_CREDENTIAL` (`agents/spam.py`, `classification.py`,
  commit `8fb1e7c`).
- Constaté : tous les déploiements (dont le worker de l'app) passés inactifs (0 worker) — à
  redémarrer avant le prochain dry-run.
- Suite CI : 140 passed. Commits poussés : `8fb1e7c`, `0027b12`, `ab03e22`.

---

## Séance du 16/12/2026 (7) — TSK30 : 502 persistant côté worker, agent v2 OK depuis bac à sable

Dernier dry-run (`de1f0eca…`, 18:59) : toujours 502 « Workflow start failed » au
POST /v2/agents/sessions depuis le worker. Test bac à sable vers `spam-v2`
(`01a28013-…`) : start_session OK → l'agent v2 est sain. Worker actif mais sur révision
`789b93f` (commits `8fb1e7c`+ non déployés côté worker). Secrets `agent_spam_id` /
`agent_classification_id` recréés (valeurs v2 à confirmer). Note : `AGENT_GMAIL_CREDENTIAL`
créé comme secret workspace (valeur non relisable, versionnable seulement).
Prochaine étape : redéployer le worker (dernière révision) + relancer ; si le 502 persiste,
rapport au support Mistral avec l'execution_id.

---

## Séance du 16/12/2026 (8) — Clôture : TSK30 bloquée (B7), agent de l'app = reliquat

Fin de séance à la demande de l'utilisateur : prochaine séance consacrée à l'appropriation du
projet. TSK30 reste en « En cours », blocage consigné dans BLOCKERS.md (B7). Constats :
`apps/agent` (déploiement `github-moanova-gmailagentv2-agent`, arrêté) est un reliquat du
scaffolding, non référencé par le code métier — à retirer proprement ou laisser arrêté.
État : worker app actif sur `f2bfd8e` ; agents `spam-v2`/`classification-v2` actifs avec pins ;
secrets `AGENT_*_ID` = IDs v2 confirmés. Kanban : TSK30 seule en « En cours », 28 tâches en
« En revue », TSK01 terminée. Suite CI : 140 passed.

---

## Séance du 21/12/2026 — Appropriation de la base de code + nettoyage + redéploiement

Séance de questions/réponses (appropriation) : arborescence du dépôt, workspaces uv et
`pyproject.toml` par package, *src layout* et `importlib.resources` pour les prompts, modules
Studio (`mistral.json`) vs packages Python, Docker/conteneurs (un par module `app`, `postgres`
managé), uv (`uv venv`/`uv sync`/`uv.lock`, `.venv`, `pyvenv.cfg`, `.pth`), `sys.path`, worker
(découverte des workflows au démarrage, processus permanent, arrêt gracieux SIGTERM), exécution
globale (web → api → worker → agents managés → Gmail, état partagé dans Postgres), UI en *pull*
sur l'API (pas de polling/push : rafraîchissement manuel en l'état), secrets (Secrets Manager
workspace, `secret:workspace:<nom>`, `AGENT_GMAIL_CREDENTIAL` = nom du credential gmail partagé,
tokens OAuth Google stockés côté plateforme), auth worker (token SA via `MISTRAL_SA_TOKEN_PATH`,
repli `MISTRAL_API_KEY`, `on_behalf_of` pour l'identité du caller).

### Actions réalisées

- Kanban : **TSK31** ajoutée en « À faire » (phase 8, dépend de #TSK22) — rafraîchissement
  automatique (polling) des pages `/runs/` et `/runs/<id>` tant qu'un run est `en_cours`.
- Nettoyage : retrait complet du reliquat de scaffolding **`apps/agent`** (16 fichiers : module
  `agent` de `mistral.json`, `deploy/docker/Dockerfile.agent`, `main.py` racine,
  `packages/py/env/src/env/agents.py`, membre workspace du `pyproject.toml`, refs
  `tests/plan_tests.md`) — validé par l'utilisateur après explication (les vrais agents sont
  les agents managés du sous-projet autonome `agents/`). Aucun reliquat v1 dans v2 (le `src/`
  vide n'existe que dans l'ancien dépôt gmailAgent v1 et le poste local).
- Commits poussés sur `dev` : `346089b` (retrait + TSK31), `42c1143` (`uv.lock` régénéré — le
  premier deploy a échoué sur `Distribution not found: file:///app/apps/agent` tant que le lock
  n'était pas régénéré).
- Vérifications locales : `uv sync --locked --all-packages` OK, `compileall` OK, `pyflakes` OK,
  **140 tests passés** (commande CI).
- **Redéploiement effectué** (`mistral deploy`, CLI v0.25.0 par clé API) : ✔ web, ✔ api, ✔ worker
  sur `42c1143` ; module `agent` plus déployé ; app URL
  `https://2c9658e2-github-moanova-gmailage-b17053ee-41fe-46cd-b4-ee6cdcc9.apps.mistral.run`.
  Avertissement non bloquant : `OTEL_METRICS_ENDPOINT` / `WORKFLOWS_BASE_URL` à renseigner dans
  l'onglet Secrets de l'app Studio.

### Blocages

- **B7 inchangé** : `502 Workflow start failed` au `POST /v2/agents/sessions` depuis le worker
  (dernière exécution en échec `ecd49b9a8a8b`). Le déploiement ne le résout pas : lancer un run
  réel reste bloqué à l'ouverture de session agent.

### Choix actés

- Le bouton « Supprimer l'app » de Studio ne sera **pas** utilisé : irréversible, ne résout pas
  B7, et le flux normal (push dev + `mistral deploy`) suffit ; vérification manuelle dans Studio
  de l'ancien déploiement agent après deploy.
- Prochaine séance : échange pédagogique sur l'authentification au lancement du workflow `run-tri`
  (worker → sessions agents managés) avant tout debug de B7 / rapport support.

# Règles et décisions de référence — gmailAgent v2

Registre autonome des **règles, contrôles et décisions** utilisés par
[`conception.md`](conception.md) et [`workflow.md`](workflow.md). Toutes les références
jusqu'ici héritées du dépôt v1 (C1–C6, règle E, D2/D43/D46/D47/D54/D63 « v1 ») y sont
**définies intégralement** : aucun renvoi externe non documenté (revue du 30/11/2026, point 5).

- Contrôles C1–C6 : définition canonique dans [`docs/architecture/validation.md`](../architecture/validation.md).
- Décisions propres à la v2 : consignées dans `SESSIONS.md` (table « Décisions clés » de chaque
  séance) et reprises ci-dessous pour la revue du 30/11/2026.

## Règles transverses

| Règle | Énoncé |
| --- | --- |
| **Règle E (dry-run par défaut)** | Aucune écriture Gmail sans validation explicite. Par défaut (`mode: dry-run`), les écritures de libellés sont **journalisées** (tracing Studio / logs), non exécutées. Le passage en mode réel est une option explicite de l'exécution (`mode: reel`) — voir D9 ci-dessous. |

## Décisions reprises de la v1 (énoncés complets)

| # | Énoncé | Statut en v2 |
| --- | --- | --- |
| D2 (v1) | Prompts, outils et schémas de sortie **versionnés avec le code** (pas d'agent enregistré externe à configurer à la main) : reproductibilité totale par le dépôt git. | Repris : les définitions d'agents (prompts + schémas stricts) restent dans le dépôt et sont déployées avec l'app/les agents managés. |
| D43 (v1) | Libellés **système** Gmail (`SPAM`, `INBOX`, `UNREAD`, `TRASH`) en dur dans le code, hors registre ; `TRASH` sort du périmètre avec la suppression. | Repris : `SPAM`/`INBOX`/`UNREAD` en dur ; plus de `TRASH` en v2. |
| D46 (v1) | **Dédoublonnage en option post-v1** : tant qu'un même message n'entre pas deux fois dans Gmail, aucun doublon intra-Gmail ; calcul déterministe et réversible, reporté. Les fondations (normalisation + empreintes, recalcul C6 à l'étape 4) restent en place. | Repris et acté pour la v2 : étape 5 **hors périmètre initial**, option ultérieure (D8 de la revue). |
| D47 (v1) | Suppression : run séparé T+24h, requête `label:"Agent/traité" label:"Agent/notification" older_than:24h` (seule la catégorie `notification` éligible), corbeille uniquement, UNREAD jamais retiré par le pipeline. | **Hors périmètre v2** (instruction utilisateur actée en amont) : aucune écriture de suppression, plus de run T+24h, plus de libellé `TRASH`. |
| D54 (v1) | **Périmètre de recherche imposé par le code** : la requête exécutée par `search_threads` est toujours celle fournie par l'orchestrateur ; une dérive est substituée et journalisée. | Repris tel quel dans l'app (l'orchestrateur/workflow construit seul les requêtes Gmail). |
| D63 (v1) | `conception-studio-apps.md` du dépôt v1 conservé comme **base de conception** d'une version du projet ayant pour objet de valider le fonctionnement des applications déployées dans Mistral Studio. | Acté : c'est la base de la présente note v2. |

## Normalisation des libellés (revue du 30/11/2026, point 4)

Le nommage des libellés de classement est normalisé dès le début du projet, tout en restant
paramétrable via le registre de libellés (`config/labels.yaml`, clé logique → libellé physique,
seule source de vérité) :

- **NFC** (normalisation Unicode) appliquée à tout libellé à la lecture du registre et avant
  toute construction de requête `label:"..."` ou comparaison — l'alphabet **latin étendu** est
  supporté nativement par Gmail en UTF-8, dont les accents français (`Agent/traité` est un
  libellé valide) ;
- convention de casse : minuscules avec accents conservés (`Agent/traité`, `Agent/a-repondre`…) ;
- longueur ≤ **225 caractères** (limite Gmail d'un nom de libellé), ≤ 10 000 libellés par boîte ;
- hiérarchie par `/` limitée au préfixe `Agent/` ; pas d'espaces de tête/queue ;
- libellés système (`SPAM`, `INBOX`, `UNREAD`) : ASCII, en dur (D43) ;
- la même normalisation NFC s'applique aux champs normalisés des contrôles C6 (Message-ID,
  triplet expéditeur/sujet/corps) — voir [validation.md](../architecture/validation.md).

## Décisions de la revue du 30/11/2026 (réponses aux retours sur conception.md)

| # | Décision | Justification |
| --- | --- | --- |
| D1 | **UI de supervision = frontend web de l'app Studio** (capability `tanstack-start`, hébergé sur Mistral Cloud avec auth/contrôle d'accès fournis, déployé par commit avec l'app). L'UI Qt locale est **écartée** du périmètre v2 ; Streamlit non retenu (pas de capability native). | La supervision (rapports, historique) est implémentable directement dans Mistral Studio via le frontend optionnel de l'app, qui consomme l'API FastAPI + Postgres. Avantage sur Qt : aucune dépendance à la machine locale, accessible partout. `AGENTS.md`/`pyproject.toml` (PySide6, `src/main.py`) à aligner en phase 1. |
| D2 | **Postgres = base de données applicative de l'app** : checkpoints de runs, historique des exécutions, rapports finaux, métriques d'observabilité. | En v1, pas de BDD : l'état persistant était les libellés Gmail + les checkpoints JSON locaux. En v2, plus de machine locale → la Postgres de l'app remplace `data/checkpoints/` et héberge ce que l'API sert au frontend. |
| D3 | Le « frontend optionnel » de Studio **n'est pas** l'UI Qt locale : c'est la capability web frontend de l'app (TanStack Start). L'UI Qt locale serait un client desktop séparé ; elle n'est plus retenue (D1). | Lève l'ambiguïté de la §2 de la note initiale. |
| D4 | **Agents persistants managés** : Agents SDK (`mistralai-agents`), déployés avec `agents deploy` (runtime géré par Mistral) ; plus de conversations `chat.completion` éphémères pour l'exécution. Définitions (prompts, schémas, outils) versionnées dans le dépôt (D2 v1 repris). Les sessions sont persistées par Mistral, reprise après crash depuis la dernière étape terminée, annulables, avec pause pour approbation ; les agents peuvent aussi tourner dans un workflow (durable agents). | Confirme la cible de la §2 ; la durabilité/reprise n'est plus à réimplémenter dans le code. |
| D5 | **Observabilité** : natif en partie (exécutions Studio : statuts, horodatages, historique, timeline live ; traces OTel par span avec entrée/sortie/latence/**tokens**/statut ; `usage` API avec `prompt_tokens_details.cached_tokens` ; Admin Panel › Usage par modèle). **Fonctionnalité additionnelle actée** : le rapport de run persisté en Postgres embarque les métriques par run (dates, durées, tokens entrée/sortie/cache lus depuis les `usage` des réponses). | Le Trace Explorer complet requiert une org Enterprise (+ rôle Observability Viewer, rétention 30 j) ; les métriques par run dans le rapport ne dépendent pas du tier. |
| D6 | Normalisation des libellés selon le tableau ci-dessus (NFC, latin étendu, ≤ 225 caractères, préfixe `Agent/`). | Point 4 des retours, validé. |
| D7 | Toutes les références héritées (C1–C6, règle E, D2/D43/D46/D47/D54/D63) sont désormais **définies dans ce dépôt** (ce fichier + `validation.md`). | Point 5 des retours : les références sont utiles, donc documentées localement. |
| D8 | **Dédoublonnage (étape 5) hors périmètre initial**, option ultérieure ; fondations C6 conservées. | Point 6 des retours, validé. |
| D9 | **Dry-run par défaut (règle E) validé, avec option explicite** : nommage normalisé des options d'exécution = input de l'exécution `{ mode: "dry-run" \| "reel", run_id? }` ; `dry-run` reste le défaut, `reel` rend le mode explicite à l'administrateur. | Point 6 des retours, validé. |
| D10 | **Tous les messages non lus sont traités en une seule exécution**, quel que soit leur nombre — le mode `--tout` de la v1 est implicite, l'option n'est pas reprise. Contraintes documentées : `execution_timeout` (défaut 1 h, opt-in au-delà), historique d'exécution borné (51 200 événements / 50 Mo → continue-as-new), 2 Mo max en entrée/sortie d'exécution (payload offloading), quotas/rate limits (429 Mistral, quotas Gmail → retry 3 tentatives + backoff), plafonds anti-boucle conservés comme **gardes**, pas comme plafond de périmètre. | Point 6 des retours, validé. Faisable sans option dédiée ; exploitable avec les gardes ci-dessus. |
| D11 | **Interruption propre d'une exécution par l'utilisateur : oui, native** — `cancel` (arrêt gracieux, statut `CANCELED`) / `terminate` (`TERMINATED`) via API (`/cancel`, `/terminate`) et UI Studio, timeout automatique (`WORKFLOW_EXECUTION_TIMED_OUT`), sessions d'agents annulables ; côté pipeline, sûreté renforcée par l'idempotence par libellés + checkpoints Postgres. | Point 6 des retours. |
| D12 | **Rapport final vs résumé** : le rapport final est le document JSON complet du run (métadonnées, synthèses validées des deux agents, messages traités, métriques), persisté en Postgres et exposé par l'API de l'app (`GET /runs`, `GET /runs/{run_id}/rapport`) et le frontend web ; le **résumé** est la vue agrégée dérivée déterministiquement du rapport (compteurs par catégorie/urgence, spams déplacés…), présentée dans l'UI. Mise à disposition de l'utilisateur : **via l'app uniquement** (frontend web + API, auth plateforme) — pas de console locale ni d'envoi de mail en v2. | Point 7 des retours. |

## Décisions de la séance du 30/11/2026 (suite) — configuration administrateur et purge

### D13 — Canaux de configuration (équivalents v1 de `config/labels.yaml` et `config/settings.yaml`)

| Niveau | Contenu | Modifié par l'administrateur via | Modalités |
| --- | --- | --- | --- |
| **Secrets** (credentials) | clés API, tokens, connection strings | **Secrets Manager** du workspace, ou onglet **Secrets de l'app dans Studio, par module** | liaison par variable d'env, valeur lue au boot du module ; changement de secret = redémarrage manuel du déploiement ; valeurs write-only, droits par rôles (Developer+) |
| **Configuration runtime non secrète** | variables d'env par module (modèle, niveaux de log, etc.) | **configuration runtime de l'app dans Studio** (par module) | sans redéploiement (hors secrets lus au boot) ; adresses inter-modules via `__APPS_MODULE_HOST` |
| **Fichiers du dépôt** (config statique) | prompts, schémas stricts, allow-list d'outils, valeurs par défaut du registre de libellés et des settings | **commit git + `mistral deploy`** (déploiement par commit) | versionné avec le code (D2 repris). Option : les prompts peuvent aussi être gérés centralement dans Studio (Prompts : versions + alias `production`, promotion sans redéploiement) — canal admin optionnel, le dépôt reste la source de vérité |
| **Config applicative à chaud** (équivalent opérationnel de `labels.yaml` / `settings.yaml`) | registre de libellés (clé logique → libellé physique), paramètres ajustables (rétention de purge, plafonds…) | **tables Postgres + UI admin de l'app** (auth/contrôle d'accès plateforme), avec historique des versions | seed initial embarqué dans le déploiement (fichier du dépôt) ; renommage de libellé = endpoint admin dédié (équivalent du `migrate-labels` v1) |

**Priorité de résolution v2** : variable d'env (runtime Studio) > table Postgres (config admin) >
fichier du dépôt > constantes du code (libellés système ASCII, D43). (En v1 : env > `settings.yaml`
> défaut du code.)

### D14 — Purge et rétention

- **Natif plateforme** : traces/observabilité conservées **30 jours** (redaction client-side par
  défaut avant export) ; entrées/sorties API 30 jours glissants sauf ZDR — et **ZDR ne couvre pas
  les produits stateful** (agents, sessions, traces) ; historiques d'exécution des workflows purgés
  automatiquement à la rétention du namespace (durée exacte côté Mistral à confirmer, B5) ;
  sessions d'agents managés : fin à la limite de lifetime/idle (24 h / 4 h par défaut, max 1 semaine
  en déployé) et **cancel explicite à la fin de chaque run** ; audit logs : Enterprise.
- **Propre à l'app (Postgres)** : **run de purge planifié** (workflow séparé, hebdomadaire) qui
  supprime les checkpoints et rapports détaillés des runs terminés de plus de
  `retention_runs_jours` (paramètre de config admin, ex. 90 j) ainsi que l'historique de
  configuration au-delà de la même rétention. **Conservés** : agrégats (résumés, métriques de
  tokens) au-delà de la rétention, libellés Gmail (état persistant du pipeline — **jamais purgés
  par l'app**), secrets (rotation, pas purge).
- **Non stocké** : le contenu des messages ne persiste pas en Postgres (ids, libellés, empreintes
  uniquement) ; les traces contiennent entrées/sorties (contenu des messages) mais sont redactées
  client-side par défaut et retenues 30 j.

# Spécification générale — gmailAgent v2 (pipeline de tri hébergé sur Mistral Studio)

> **Statut** : note de conception initiale (27/11/2026), **revue et amendée le 30/11/2026**
> (retours utilisateur sur cette note : réponses actées intégrées ci-dessous et détaillées dans
> [decisions.md](decisions.md)). Elle pourra encore être amendée durant la première phase du
> projet (phase 1 du [plan macro](../projet/plan-macro.md)).
>
> **Base** : `conception-studio-apps.md` du dépôt v1 (`gmailAgent`, décision D63 — définie dans
> [decisions.md](decisions.md) : document conservé comme base d'une autre version du projet, dont
> l'objet est de valider le fonctionnement des applications déployées dans Mistral Studio).
>
> **Modification de périmètre actée par l'utilisateur** : la partie **suppression des messages**
> (transfert dans `TRASH` après délai de grâce de 24 h — décision D47, définie dans
> [decisions.md](decisions.md)) est **hors périmètre de la v2**.

Workflow : [workflow.md](workflow.md). Suivi des tâches : [kanban](../projet/kanban.md).

## 1. Contexte et objectifs

### 1.1 Contexte

L'ensemble des messages personnels de l'utilisateur est consolidé dans une boîte Gmail unique.
Trois catégories de messages coexistent : les messages natifs Gmail, les messages reroutés depuis
d'autres messageries, et les messages indûment filtrés en spam (repris de la v1).

### 1.2 Objectifs v2

- Exécuter le pipeline de tri **sans dépendance à la machine locale** : exécution 24/7 hébergée,
  déclencheurs serveur (remplacement du cron local), authentification et contrôle d'accès
  fournis par la plateforme ;
- **deux agents** seulement : agent spam et agent classification — l'agent suppression de la v1
  est supprimé, ainsi que le run T+24h associé ;
- une **UI de supervision hébergée dans Mistral Studio** (frontend web de l'app, capability
  `tanstack-start`) pour consulter les rapports de runs et l'historique via l'API de l'app —
  l'UI Qt locale prévue initialement est écartée (voir §8, décision D1 de la revue) ;
- conserver tous les invariants de sécurité de la v1 (validation programmatique C1–C6 —
  [validation.md](../architecture/validation.md), dry-run règle E, moindre privilège).

### 1.3 Hors périmètre v2

- **Toute suppression de messages** : plus de run de suppression T+24h, plus de libellé `TRASH`,
  plus de clause `older_than:24h`. Le pipeline n'effectue **aucune écriture de suppression** ;
  seules des écritures de libellés sont possibles (`label_message`).
- **Dédoublonnage (étape 5)** : hors périmètre initial, option pour une implémentation
  ultérieure (D46 repris, D8 de la revue du 30/11/2026) ; les fondations C6 (normalisation +
  empreintes recalculées) restent en place à l'étape 4.

## 2. Cible de déploiement : Mistral Studio (Apps)

- **App déployable** : API Python + Postgres + agents + workflows + frontend optionnel, hébergée
  sur Mistral Cloud (auth/accès fournis par la plateforme).
- **Déploiement par commit** depuis le dépôt GitHub via le Mistral CLI
  (`mistral init --preset app` → `mistral dev` → `mistral deploy`) : le code reste versionné dans
  git, déployé par commit.
- **Managed agents** (Agents SDK Python, `agents deploy`) : runtime géré par Mistral, durable,
  reprise après crash.
- **Connecteurs** (dont Gmail en built-in, authentification déléguée au connecteur),
  **Secrets Manager**, **triggers/webhooks**, tracing/observabilité.
- **Contraintes** : Apps en public preview (API/comportement susceptibles d'évoluer) ; plan
  incluant Apps requis (hors Free).
- **Rôle de chaque composant (réponses actées le 30/11/2026)** :
  - **Postgres** = base de données applicative de l'app : checkpoints de runs, historique des
    exécutions, rapports finaux, métriques d'observabilité (remplace les checkpoints JSON
    locaux de la v1 — en v2 il n'y a plus de machine locale pour les stocker) ;
  - **frontend optionnel** = capability `tanstack-start` (app web en `apps/web`), hébergée avec
    auth/contrôle d'accès fournis — **ce n'est pas l'UI Qt locale** (§8) ;
  - **agents managés** (`mistralai-agents`, `agents deploy`) : oui, la v2 utilise des agents
    **persistants et managés** (sessions stockées par Mistral, reprise après crash, annulation
    possible), pas le mécanisme `chat.completion` éphémère de la v1 ; les définitions (prompts,
    schémas, outils) restent versionnées dans le dépôt.

## 3. Correspondance composant par composant (v1 local → v2 Studio)

| Composant v1 (local) | v2 (Studio) |
| --- | --- |
| Orchestrateur CLI Python, lancé sur le poste | API Python / worker de workflow de l'app, déployé par `mistral deploy` |
| cron local | triggers / webhooks Studio |
| checkpoints JSON (`data/checkpoints/`) | Postgres de l'app + reprise durable des workflows (resume après crash) |
| `logs/gmailagent.log` | logs et tracing Studio |
| token OAuth Gmail local (`data/gmail_token.json`) | connecteur Gmail enregistré dans Studio (consentement via le connecteur) |
| `MISTRAL_API_KEY` en variable d'environnement | inutile côté hébergé (inférence native) ; autres secrets via Secrets Manager |
| prompts + schémas stricts + allow-list `OUTILS_GMAIL` | agents Studio (Agents SDK) ou définitions d'agent du projet, versionnées dans le dépôt |
| registre de libellés `config/labels.yaml` + `config/settings.yaml` | embarqués dans le déploiement (fichiers du dépôt) |
| — (pas d'UI en v1) | Frontend web de l'app Studio (capability `tanstack-start`) : rapports de runs + historique via l'API de l'app |

## 4. Pipeline retenu (run de tri unique)

L'ordre est imposé : le spam est traité avant la classification, afin que les messages replacés
rejoignent le pool des non lus à classer.

| # | Étape | Type | Environnement | Sorties |
| --- | --- | --- | --- | --- |
| 1 | Lecture spam — conversation agent spam (`in:spam -label:"Agent/spam-confirme"`) | agentique | Studio + Gmail | `synthese_spam` (JSON) |
| 2 | Validation spam ; si `deplaces` → `Agent/valide-spam` + `Agent/traité`, retrait SPAM, remise INBOX ; si `aucun_message` → `Agent/spam-confirme` sur les messages lus laissés en spam | programmatique | Studio (+ écritures de libellés Gmail) | ok / rejet (interrompt le run) |
| 3 | Lecture non lus — conversation agent classification (`is:unread -label:"Agent/traité"`) | agentique | Studio + Gmail | `synthese_classification` (JSON) |
| 4 | Validation classification : recalcul C6 des empreintes depuis la lecture API réelle (rejet si écart, avant toute écriture), puis catégorie + `Agent/traité` | programmatique | Studio (+ écritures de libellés Gmail) | ok / rejet |
| 5 | Dédoublonnage — **hors périmètre initial** (option ultérieure ; fondations C6 en place : clé primaire `Message-ID` normalisé, empreinte SHA-256 du triplet expéditeur/sujet/corps) | programmatique | Studio | — |
| 6 | Agrégation et restitution — rapport final JSON (avec métriques de run : dates, durées, tokens entrée/sortie/cache), checkpoint final Postgres, résumé agrégé exposé par l'API | programmatique | Studio | rapport final + résumé |

### 4.1 Options d'exécution (nommage normalisé, revue du 30/11/2026)

Un run se lance par trigger/schedule, webhook, UI Studio ou API. Son input normalisé est
`{ mode: "dry-run" | "reel", run_id? }` :

- `mode` : `dry-run` **par défaut** (règle E), `reel` explicite pour l'administrateur ;
- `run_id` optionnel (reprise sur incident ; correspond à l'`execution_id` Studio).

**Tous les messages non lus sont traités en une seule exécution**, quel que soit leur nombre :
le mode `--tout` de la v1 est implicite et l'option n'est pas reprise. Contraintes de
faisabilité/exploitabilité documentées : `execution_timeout` (1 h par défaut, opt-in au-delà),
historique d'exécution borné (51 200 événements / 50 Mo → `continue-as-new`), 2 Mo max en
entrée/sortie d'exécution (payload offloading ; le contenu des messages ne transite de toute
façon pas dans le payload du workflow, seules les ids), quotas/rate limits (429 Mistral, quotas
Gmail → retry 3 tentatives, backoff exponentiel avec jitter), plafonds anti-boucle conservés
comme gardes. Aucun plafond de périmètre par run.

### 4.2 Interruption propre d'une exécution

Native côté Studio : `cancel` (arrêt gracieux, `CANCELED`) / `terminate` (`TERMINATED`) via API
et UI Studio, timeout automatique. Sûreté côté pipeline : idempotence par libellés + checkpoints
Postgres (un run interrompu puis relancé ne retraite pas les étapes déjà validées).

## 5. Agents, contrats et outils

- **Agents persistants managés** (Agents SDK `mistralai-agents`, `agents deploy`) : définitions
  d'agent versionnées avec le code (prompts + schéma de sortie strict, enums construits
  dynamiquement depuis le registre de libellés) ; sessions persistées par Mistral, reprise
  après crash, annulables — plus de conversations `chat.completion` éphémères (réponse actée
  le 30/11/2026, D4 de [decisions.md](decisions.md)).
- Enveloppe commune `{statut, messages, erreur?, meta: {run_id, etape, agent, timestamp}}` ;
  contrats orchestrateur typés (Pydantic) côté app.
- **Allow-list d'outils (moindre privilège)** : `search_threads`, `get_thread`, `get_message`,
  `label_message`, `list_labels`. Aucun agent ne peut envoyer ni supprimer. Le libellé `TRASH`
  sort du périmètre avec la suppression.
- L'orchestrateur (workflow de l'app) est le **seul médiateur** : les agents ne s'appellent
  jamais entre eux.
- Registre des libellés `Agent/*` (clé logique → libellé physique), seule source de vérité pour
  les libellés ; libellés système `SPAM`/`INBOX` en dur. Libellés v2 : `Agent/traité`,
  `Agent/a-repondre`, `Agent/information`, `Agent/notification`, `Agent/valide-spam`,
  `Agent/spam-confirme` (le libellé UNREAD n'est jamais retiré par le pipeline).
- **Normalisation des libellés** (actée le 30/11/2026) : NFC à la lecture du registre et avant
  toute requête/comparaison, alphabet latin étendu supporté (accents français inclus), casse
  minuscule avec accents conservés, ≤ 225 caractères, hiérarchie limitée au préfixe `Agent/` —
  détail dans [decisions.md](decisions.md).

## 6. Invariants de sécurité à re-porter dans l'app

Rien n'est fourni clé en main par la plateforme :

- validation programmatique **C1–C6** — définition canonique :
  [docs/architecture/validation.md](../architecture/validation.md) (collecte des ids réels,
  validation de la synthèse, extraction JSON, empreintes recalculées depuis les lectures
  réelles via le connecteur Gmail) ;
- gardes : complétude de lecture (threads/messages), plafond anti-boucle (plafonds d'appels
  d'outils et de lectures), **substitution de la requête `search_threads`** par celle fournie par
  l'orchestrateur (périmètre imposé par le code — D54 repris, [decisions.md](decisions.md)) ;
- **dry-run par défaut (règle E**, définie dans [decisions.md](decisions.md)) réimplémenté
  explicitement dans l'app, avec option explicite `mode: reel` (§4.1) : aucune écriture Gmail
  sans validation explicite — en dry-run, les écritures sont journalisées (tracing Studio),
  non exécutées ;
- prompts versionnés avec le code (D2 repris, [decisions.md](decisions.md)) ;
- un rejet interrompt le run, est journalisé avec son motif, et n'est jamais restitué tel quel
  à l'utilisateur ;
- reprise sur incident : checkpoints Postgres + workflows durables (resume après crash) ;
  idempotence par requêtes construites depuis le registre de libellés ;
- retry sur erreurs transitoires (429/5xx) : 3 tentatives, backoff exponentiel avec jitter
  (base 2 s).

## 7. Données, secrets, confidentialité

- Le contenu des messages transite déjà vers l'API Mistral ; l'hébergement ajoute un **accès
  serveur via le connecteur Gmail** : préférer les endpoints régionaux UE et le zero data
  retention si requis.
- Plus de token Google en local : consentement via le connecteur ; secrets restants dans le
  Secrets Manager de Studio.

### 7.1 Canaux de configuration (équivalents de `labels.yaml` / `settings.yaml` — réponse actée le 30/11/2026, D13)

L'administrateur dispose de quatre canaux, du plus volatile au plus versionné (détail et priorité
de résolution dans [decisions.md](decisions.md) D13) :

1. **Secrets** → Secrets Manager du workspace / onglet Secrets de l'app par module dans Studio
   (liaison env var lue au boot ; changement = redémarrage manuel du déploiement) ;
2. **configuration runtime non secrète** → variables d'env par module, modifiables dans Studio
   sans redéploiement ;
3. **fichiers du dépôt** (prompts, schémas, allow-list, valeurs par défaut) → commit git +
   `mistral deploy` ; les prompts peuvent en option être gérés centralement dans Studio
   (versions + alias, promotion sans redéploiement) ;
4. **config applicative à chaud** (registre de libellés clé logique → libellé physique,
   paramètres ajustables comme la rétention de purge) → **tables Postgres + UI admin de l'app**
   (auth plateforme), seed initial embarqué dans le déploiement ; renommage de libellé via
   endpoint admin dédié (équivalent `migrate-labels` v1).

### 7.2 Purge et rétention (réponse actée le 30/11/2026, D14)

- **Natif plateforme** : traces retenues **30 jours** (redaction client-side par défaut) ;
  entrées/sorties API 30 jours glissants sauf ZDR (ZDR exclu des produits stateful : agents,
  sessions, traces) ; historiques d'exécution workflows purgés à la rétention du namespace ;
  sessions d'agents : limites de lifetime/idle + **cancel explicite à la fin de chaque run**.
- **Propre à l'app** : run de purge planifié (workflow séparé, hebdomadaire) supprimant en
  Postgres les checkpoints/rapports détaillés des runs terminés de plus de `retention_runs_jours`
  (config admin, ex. 90 j) et l'historique de configuration au-delà ; **conservés** : agrégats
  (résumés, métriques tokens), libellés Gmail (jamais purgés par l'app), secrets (rotation).
- Le contenu des messages ne persiste pas en Postgres (ids, libellés, empreintes uniquement).

## 8. UI de supervision (réponse actée le 30/11/2026)

**Oui, la supervision peut être implémentée directement dans Mistral Studio** : l'app (preset
`mistral init --preset app`) inclut une capability **web frontend** (`tanstack-start`, app en
`apps/web`), hébergée sur Mistral Cloud avec **authentification et contrôle d'accès fournis par
la plateforme**, déployée par commit avec le reste de l'app. Elle consulte l'API FastAPI + la
Postgres de l'app pour afficher les rapports de runs et l'historique. **Aucune écriture Gmail
depuis l'UI** : lecture seule via l'API de l'app.

- **Streamlit** : pas une capability fournie par le CLI. L'app générée étant un dépôt simple
  (templates éditables, Dockerfiles), un module Streamlit custom serait techniquement
  envisageable mais **non supporté/scaffoldé** — non retenu.
- **Contraintes vs une UI Qt locale** : le frontend web supprime toute dépendance à la machine
  locale (objectif 24/7) et bénéficie de l'auth plateforme, au prix d'une UI navigateur et des
  contraintes Apps (public preview, plan payant). L'UI Qt locale (PySide6, poste de travail,
  polling de l'API) reste techniquement possible mais est **écartée** comme redondante (décision
  D1 de [decisions.md](decisions.md)) — `AGENTS.md`/`pyproject.toml` seront alignés en phase 1.
- Le lancement manuel d'un run (y compris `mode: reel`) se fait via l'UI Studio (formulaire
  d'input généré depuis la signature du workflow), un trigger/webhook ou l'API — pas via une UI
  locale.

## 9. Observabilité (réponse actée le 30/11/2026)

- **Dates et durées d'exécution : natif.** Chaque exécution de workflow a un `execution_id`, des
  statuts horodatés, un historique d'événements requêtable (API) et une timeline live dans la
  console Studio ; les logs/tracing du worker sont visibles sur la page d'exécution (export
  OpenTelemetry par défaut vers l'observabilité hébergée Mistral ; capability `observability` de
  l'app pour les traces SDK + workflow).
- **Tokens (entrées, sorties, cache) : natif au niveau des traces.** Chaque span de trace porte
  entrée, sortie, latence, **comptes de tokens** et statut ; le `usage` des réponses API distingue
  `prompt_tokens` / `completion_tokens` et `prompt_tokens_details.cached_tokens` (cache facturé
  à 10 % ; Admin Panel › Usage pour le cache par modèle). Le Trace Explorer complet
  (recherche/filtrage, rétention 30 j) requiert une **organisation Enterprise** et le rôle
  Observability Viewer.
- **Fonctionnalité additionnelle actée** : pour ne pas dépendre du tier, le **rapport de run
  persisté en Postgres** embarque les métriques agrégées par run — dates/durées et tokens
  entrée/sortie/cache lus depuis les `usage` des réponses des agents (étape 6, §4) — servies
  par l'API et affichées dans le frontend web.

## 10. Risques et limites

- Apps en **public preview** (changements d'API possibles) ; plan payant requis ;
- ce n'est **pas un copier-coller** : l'orchestration est à réécrire en composants app/workflow,
  avec toutes les gardes de sécurité à re-porter (§6) ;
- le plan de tests est à rejouer dans le nouvel environnement : **dry-run d'abord, puis petit
  périmètre réel** (règle E).

## 11. Plan de migration indicatif

1. scaffolder l'app (`mistral init --preset app`), dépôt GitHub, déploiement manuel ;
2. porter prompts / schémas / agents (Agents SDK) ;
3. porter l'orchestrateur en workflow + validations et gardes (hooks pour la logique custom) ;
4. connecter le connecteur Gmail et les secrets ; supprimer le token local ;
5. mettre en place le trigger périodique de tri (**plus de run de suppression T+24h**) ;
6. rejouer les tests : dry-run d'abord, puis petit périmètre réel.

## 12. Points ouverts (à arbitrer en phase 1)

- alignement d'`AGENTS.md`/`pyproject.toml` avec la décision D1 (frontend web Studio retenu,
  UI Qt locale écartée) ;
- confirmation du tier d'organisation (Trace Explorer Enterprise ou non) pour l'observabilité
  avancée — les métriques par run du rapport final (D5) couvrent le besoin indépendamment ;
- autres exclusions à compléter.

## 13. Références

- Locales : [decisions.md](decisions.md) (règles et décisions, dont reprises v1 détaillées),
  [docs/architecture/validation.md](../architecture/validation.md) (C1–C6 canonique),
  [workflow.md](workflow.md)
- `conception-studio-apps.md`, dépôt v1 `gmailAgent` (D63) — base de cette note (référentiel v1,
  non requis pour lire cette note)
- [Apps overview](https://docs.mistral.ai/studio/apps/overview) et
  [Available capabilities](https://docs.mistral.ai/studio/apps/capabilities) (frontend
  `tanstack-start`, API FastAPI, Postgres, worker workflows, capability `observability`) —
  consultés le 30/11/2026
- [Observability](https://docs.mistral.ai/studio/observability) (spans : entrée/sortie/latence/
  tokens/statut ; Trace Explorer Enterprise) et
  [Workflow observability](https://docs.mistral.ai/studio/workflows/observability)
- [Executions](https://docs.mistral.ai/studio/workflows/getting-started/core_concepts/executions)
  (statuts, `/cancel`, `/terminate`),
  [Core concepts — Workflows](https://docs.mistral.ai/studio/workflows/getting-started/core_concepts/workflows)
  (`execution_timeout` 1 h par défaut, limites 2 Mo I/O),
  [Events](https://docs.mistral.ai/studio/workflows/getting-started/core_concepts/events)
  (historique 51 200 événements / 50 Mo, continue-as-new)
- [Prompt caching](https://docs.mistral.ai/studio/conversations/advanced/prompt-caching)
  (`usage.prompt_tokens_details.cached_tokens`) ;
  [Managed Agents](https://docs.mistral.ai/studio/agents) (Agents SDK, `agents deploy`,
  sessions persistantes)
- [Secrets Manager](https://docs.mistral.ai/studio/secrets) et
  [Deploy an app](https://docs.mistral.ai/studio/apps/deploy) (onglet Secrets/runtime
  configuration par module, `mistral apps logs`) ;
  [Prompts — versions et alias](https://docs.mistral.ai/studio/prompts-and-skills/use-prompts-in-chat-completions)
  (promotion sans redéploiement) ;
  [Governance](https://docs.mistral.ai/studio/governance) (traces redactées client-side, rétention
  30 j, ZDR hors produits stateful ; audit logs Enterprise) — consultés le 30/11/2026
- Agents SDK / managed agents, Workflows, Connectors, Secrets Manager : `docs.mistral.ai/studio`

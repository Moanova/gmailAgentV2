# Spécification générale — gmailAgent v2 (pipeline de tri hébergé sur Mistral Studio)

> **Statut** : note de conception initiale (27/11/2026). Elle pourra être **revue et amendée
> durant la première phase du projet** (phase 1 du [plan macro](../projet/plan-macro.md)).
>
> **Base** : `conception-studio-apps.md` du dépôt v1 (`gmailAgent`, décision D63 v1 : document
> conservé comme base d'une autre version du projet, dont l'objet est de valider le
> fonctionnement des applications déployées dans Mistral Studio).
>
> **Modification de périmètre actée par l'utilisateur** : la partie **suppression des messages**
> (transfert dans `TRASH` après délai de grâce de 24 h — décision D47 v1) est **hors périmètre
> de la v2**.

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
- une **UI Qt locale** (PySide6, lancée par `.venv/bin/python src/main.py`) de supervision de
  l'app hébergée (rapports de runs, historique) — périmètre à préciser en phase 1 ;
- conserver tous les invariants de sécurité de la v1 (validation programmatique C1–C6, dry-run,
  moindre privilège).

### 1.3 Hors périmètre v2

- **Toute suppression de messages** : plus de run de suppression T+24h, plus de libellé `TRASH`,
  plus de clause `older_than:24h`. Le pipeline n'effectue **aucune écriture de suppression** ;
  seules des écritures de libellés sont possibles (`label_message`).
- (autres exclusions à compléter en phase 1)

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
| — (pas d'UI en v1) | UI Qt locale PySide6 (`src/main.py`) de supervision |

## 4. Pipeline retenu (run de tri unique)

L'ordre est imposé : le spam est traité avant la classification, afin que les messages replacés
rejoignent le pool des non lus à classer.

| # | Étape | Type | Environnement | Sorties |
| --- | --- | --- | --- | --- |
| 1 | Lecture spam — conversation agent spam (`in:spam -label:"Agent/spam-confirme"`) | agentique | Studio + Gmail | `synthese_spam` (JSON) |
| 2 | Validation spam ; si `deplaces` → `Agent/valide-spam` + `Agent/traité`, retrait SPAM, remise INBOX ; si `aucun_message` → `Agent/spam-confirme` sur les messages lus laissés en spam | programmatique | Studio (+ écritures de libellés Gmail) | ok / rejet (interrompt le run) |
| 3 | Lecture non lus — conversation agent classification (`is:unread -label:"Agent/traité"`) | agentique | Studio + Gmail | `synthese_classification` (JSON) |
| 4 | Validation classification : recalcul C6 des empreintes depuis la lecture API réelle (rejet si écart, avant toute écriture), puis catégorie + `Agent/traité` | programmatique | Studio (+ écritures de libellés Gmail) | ok / rejet |
| 5 | Dédoublonnage — **à arbitrer en phase 1** (no-op en v1, D46 v1 ; fondations C6 en place : clé primaire `Message-ID` normalisé, empreinte SHA-256 du triplet expéditeur/sujet/corps) | programmatique | Studio | — |
| 6 | Agrégation et restitution — rapport final JSON, checkpoint final Postgres | programmatique | Studio | rapport final + résumé |

## 5. Agents, contrats et outils

- Conversations éphémères de la v1 (D2 v1) → agents Studio / définitions d'agent du projet,
  versionnées avec le code : prompts + schéma de sortie strict (`response_format.json_schema`,
  `strict: true`), enums construits dynamiquement depuis le registre de libellés.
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

## 6. Invariants de sécurité à re-porter dans l'app

Rien n'est fourni clé en main par la plateforme :

- validation programmatique **C1–C6** (`collecter_ids_reels`, `valider_synthese`,
  `extraire_json`, empreintes recalculées depuis les lectures réelles) ;
- gardes : complétude de lecture (threads/messages), plafond anti-boucle (plafonds d'appels
  d'outils et de lectures), **substitution de la requête `search_threads`** par celle fournie par
  l'orchestrateur (périmètre imposé par le code, D54 v1) ;
- **dry-run par défaut (règle E)** réimplémenté explicitement dans l'app : aucune écriture Gmail
  sans validation explicite — en dry-run, les écritures sont journalisées (tracing Studio), non
  exécutées ;
- prompts versionnés avec le code (D2 v1) ;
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

## 8. UI locale (Qt)

Application de bureau PySide6 (`src/main.py`, tests offscreen) de **supervision** de l'app
hébergée : consultation des rapports de runs et de l'historique via l'API de l'app. **Aucune
écriture Gmail directe depuis le poste local.** Périmètre à préciser en phase 1 (revue manuelle,
lancement de dry-run, etc.).

## 9. Risques et limites

- Apps en **public preview** (changements d'API possibles) ; plan payant requis ;
- ce n'est **pas un copier-coller** : l'orchestration est à réécrire en composants app/workflow,
  avec toutes les gardes de sécurité à re-porter (§6) ;
- le plan de tests est à rejouer dans le nouvel environnement : **dry-run d'abord, puis petit
  périmètre réel** (règle E).

## 10. Plan de migration indicatif

1. scaffolder l'app (`mistral init --preset app`), dépôt GitHub, déploiement manuel ;
2. porter prompts / schémas / agents (Agents SDK) ;
3. porter l'orchestrateur en workflow + validations et gardes (hooks pour la logique custom) ;
4. connecter le connecteur Gmail et les secrets ; supprimer le token local ;
5. mettre en place le trigger périodique de tri (**plus de run de suppression T+24h**) ;
6. rejouer les tests : dry-run d'abord, puis petit périmètre réel.

## 11. Points ouverts (à arbitrer en phase 1)

- dédoublonnage (étape 5) : activer en v2 ou rester no-op ?
- périmètre exact de l'UI Qt locale ;
- dépendances du projet selon le rôle de l'UI locale (libs Google nécessaires ou non côté local,
  le connecteur Gmail étant côté Studio).

## 12. Références

- `conception-studio-apps.md`, dépôt v1 `gmailAgent` (D63 v1) — base de cette note
- `conception.md` / `workflow.md` du dépôt v1 — pipeline v1 (dont la partie suppression, retirée ici)
- [Apps overview — Mistral Docs](https://docs.mistral.ai/studio/apps/overview)
- Agents SDK / managed agents, Workflows, Connectors, Secrets Manager : `docs.mistral.ai/studio`

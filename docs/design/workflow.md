# Workflow général de la v2 — Schéma Mermaid

Ce document matérialise le pipeline décrit dans [conception.md](conception.md) sous forme de
diagramme Mermaid. Il distingue les **phases agentiques** (agent managé, LLM + outils Gmail) des
**phases programmatiques** (code déterministe : validation, orchestration), et situe chaque action
dans son **environnement** : Mistral Studio (app hébergée, incluant le frontend web) ou serveur
Gmail.

> **Périmètre v2** : run de tri unique. Le run de suppression T+24h (corbeille `TRASH`) de la v1
> est **supprimé** — aucune écriture de suppression n'existe en v2. Le **dédoublonnage (étape 5)
> est hors périmètre initial** (option ultérieure).
>
> **Revue du 30/11/2026** : réponses actées (UI de supervision = frontend web de l'app Studio,
> options d'exécution normalisées `{ mode, run_id? }`, tous les non lus en une exécution,
> interruption propre native, observabilité) — détails dans [decisions.md](decisions.md).

## Légende

| Forme / couleur | Signification |
| --- | --- |
| 🔷 Nœud bleu (bordure bleue) | **Phase agentique** : agent managé (LLM + outils Gmail) |
| 🟩 Nœud vert (bordure verte) | **Phase programmatique** : code déterministe (validation, orchestration, agrégation) |
| Losange | **Passage conditionnel** : la validation décide de la suite |
| Ligne pleine `ok` | Passage à l'étape suivante |
| Ligne pleine `rejet` | Interruption du run, journalisation du motif, statut `echec_technique` |
| Ligne pointillée `cancel/terminate` | **Interruption propre par l'utilisateur** (API Studio `/cancel`, `/terminate`, UI Studio) — statut `CANCELED`/`TERMINATED` |
| Sous-graphes | **Environnements** : Mistral Studio (hébergé : frontend web + API + Postgres + worker + agents), serveur Gmail |

## Diagramme

```mermaid
flowchart TD
    subgraph STUDIO["Mistral Studio — app hébergée (frontend web + API FastAPI + Postgres + worker workflows + agents managés)"]
        direction TB
        T0(["Trigger / schedule / webhook / UI Studio / API<br/>input normalisé : { mode: dry-run|reel, run_id? }<br/>dry-run par défaut (règle E) — tous les non lus en UNE exécution"]):::prog
        A0(["Démarrage du run<br/>run_id (= execution_id), checkpoint initial (Postgres)"]):::prog
        A1[/"Étape 1 — Lecture spam<br/>agent managé spam (LLM + outils Gmail)"/]:::agent
        A2{"Étape 2 — Validation spam<br/>cohérence, authenticité, complétude"}:::prog
        A3[/"Étape 3 — Lecture non lus (tous les non lus)<br/>agent managé classification (LLM + outils Gmail)"/]:::agent
        A4{"Étape 4 — Validation classification<br/>IDs, complétude, empreintes recalculées (C6)"}:::prog
        A5["Étape 5 — Dédoublonnage<br/>(HORS périmètre initial — option ultérieure)"]:::prog
        A6["Étape 6 — Agrégation et restitution<br/>rapport final JSON + métriques de run (dates, durées, tokens entrée/sortie/cache)<br/>+ résumé agrégé, checkpoint final (Postgres)"]:::prog
        A7(["Fin du run"]):::prog
        RJ[/"Journalisation du motif de rejet (tracing Studio)<br/>arrêt du run — statut echec_technique"/]:::prog
        INT(["Interruption propre par l'utilisateur<br/>cancel (CANCELED) / terminate (TERMINATED)<br/>via API Studio ou UI Studio — reprise sûre (checkpoints + idempotence libellés)"]):::prog
        DB[("Postgres<br/>checkpoints + état des runs + rapports + métriques")]:::prog
        API["API FastAPI<br/>GET /runs, GET /runs/{run_id}/rapport<br/>(lecture seule pour l'UI)"]:::prog
        WEB["Frontend web (tanstack-start)<br/>supervision : rapports de runs + historique<br/>lancement manuel d'un run (mode reel)"]:::prog

        T0 --> A0
        A0 --> A1
        A1 --> A2
        A2 -- "ok" --> A3
        A2 -- "rejet" --> RJ
        A3 --> A4
        A4 -- "ok" --> A5
        A4 -- "rejet" --> RJ
        RJ --> A7
        A5 --> A6
        A6 --> A7
        T0 -. "cancel / terminate" .-> INT
        A0 -. "cancel / terminate" .-> INT
        INT -. "reprise possible (run_id)" .-> A0
        A0 -. "checkpoint" .-> DB
        A6 -. "checkpoint final + rapport" .-> DB
        A6 -->|"rapport de run (JSON) + résumé"| API
        API -->|"lecture seule"| WEB
    end

    subgraph GMAIL["Serveur Gmail — API (via connecteur Studio)"]
        direction TB
        G1[/"Lecture : search_threads, get_thread,<br/>get_message, list_labels"/]
        G2[/"Écriture de libellés uniquement : label_message<br/>(Agent/traité, catégorie, Agent/valide-spam,<br/>retrait SPAM, remise INBOX) — jamais de suppression"/]
        G3[("État persistant : libellés Agent/*<br/>+ SPAM / INBOX (système)")]

        G1 --> G3
        G2 --> G3
    end

    A1 -->|"appels outils via connecteur"| G1
    A3 -->|"appels outils via connecteur"| G1
    A2 -->|"recalcul empreintes, lecture API"| G1
    A4 -->|"recalcul empreintes, lecture API"| G1
    A2 -->|"libellés (dry-run : journalisés seulement)"| G2
    A4 -->|"libellés (dry-run : journalisés seulement)"| G2

    classDef agent fill:#dbeafe,stroke:#1d4ed8,stroke-width:2px,color:#1e3a8a;
    classDef prog fill:#dcfce7,stroke:#15803d,stroke-width:2px,color:#14532d;
```

## Lecture du schéma

### Run de tri (unique run v2)

| # | Étape | Type | Environnement | Condition de passage à la suivante |
| --- | --- | --- | --- | --- |
| 0 | Déclenchement (trigger/schedule/webhook/UI/API) + démarrage du run, checkpoint initial Postgres. Input normalisé `{ mode: "dry-run" \| "reel", run_id? }` ; **tous les non lus en une seule exécution** (pas d'option `--tout`) | Programmatique | Mistral Studio | Toujours (création du `run_id`) |
| 1 | Lecture spam — agent managé spam | **Agentique** | Studio + serveur Gmail | Synthèse produite (quel que soit le statut) |
| 2 | Validation spam | Programmatique | Studio (+ libellés Gmail) | `ok` si statut cohérent, IDs authentifiés, synthèse complète ; `rejet` sinon. Si `aucun_message` : `Agent/spam-confirme` sur les messages lus laissés en spam (idempotence). Si `deplaces` : `Agent/valide-spam` + `Agent/traité`, retrait SPAM, remise INBOX |
| 3 | Lecture non lus — agent managé classification (`is:unread -label:"Agent/traité"`) | **Agentique** | Studio + serveur Gmail | Validation spam passée (ordre imposé : spam avant classification) |
| 4 | Validation classification | Programmatique | Studio (+ libellés Gmail) | `ok` si cohérence + authenticité + complétude + empreintes recalculées conformes ; `rejet` sinon. Application catégorie + `Agent/traité` |
| 5 | Dédoublonnage — **hors périmètre initial** (option ultérieure ; fondations C6 en place) | Programmatique | Studio | Validation classification passée |
| 6 | Agrégation et restitution (rapport final JSON + métriques de run + résumé, checkpoint final Postgres, exposé via l'API) | Programmatique | Studio | Dédoublonnage terminé |
| 7 | Fin du run | Programmatique | Studio | — |

### Environnements des actions

| Environnement | Rôle | Actions |
| --- | --- | --- |
| **Mistral Studio** (hébergé) | App déployée : frontend web (`tanstack-start`, auth/contrôle d'accès plateforme), API FastAPI, Postgres (checkpoints, rapports, métriques), worker de workflows, agents managés (Agents SDK, `agents deploy`), tracing/observabilité, Secrets Manager, triggers | Orchestration du run, agents LLM (inférence native), validations C1–C6, checkpoints, rapport final + résumé, exposition lecture seule des rapports à l'UI ; lancement manuel d'un run (`mode: reel`) |
| **Serveur Gmail** | Boîte de l'utilisateur, accessible via le connecteur Studio (consentement délégué au connecteur) | Lectures (`search_threads`, `get_thread`, `get_message`, `list_labels`) ; **écritures de libellés uniquement** (`label_message`) — aucune suppression, aucun envoi |

> L'**UI Qt locale** prévue initialement est **écartée** (décision D1 de la revue du 30/11/2026) :
> la supervision se fait dans le frontend web de l'app. Aucun environnement local n'intervient
> dans le run.

## Mécanismes transverses (non représentés pour la lisibilité)

- **Reprise sur incident** : à chaque étape validée, un checkpoint est persisté dans Postgres ;
  les workflows Studio reprennent après crash (resume). L'idempotence est en outre garantie par les
  requêtes construites depuis le registre de libellés (classification
  `is:unread -label:"Agent/traité"`, spam `in:spam -label:"Agent/spam-confirme"`).
- **Interruption propre par l'utilisateur** : `cancel` (arrêt gracieux, `CANCELED`) /
  `terminate` (`TERMINATED`) via l'API Studio (`/cancel`, `/terminate`) et l'UI Studio, plus
  timeout automatique (`WORKFLOW_EXECUTION_TIMED_OUT`) ; sessions d'agents annulables. Reprise
  sûre grâce aux checkpoints + idempotence par libellés.
- **Retry sur erreur transitoire** : chaque phase agentique est retentée (3 tentatives, backoff
  exponentiel avec jitter, base 2 s) sur les erreurs 429/5xx (inférence Mistral et outils Gmail).
- **Garde-fou anti-boucle** : plafonds d'appels d'outils et de lectures ; au-delà, abandon
  propre du run. (Pas de plafond de périmètre par run : tous les non lus sont traités en une
  exécution — contraintes : `execution_timeout`, historique borné 51 200 événements / 50 Mo avec
  `continue-as-new`, 2 Mo I/O par exécution.)
- **Périmètre de recherche imposé par le code** (D54 repris, [decisions.md](decisions.md)) : la
  requête exécutée par `search_threads` est toujours celle fournie par l'orchestrateur ; une
  dérive est substituée et journalisée.
- **Dry-run par défaut (règle E**, [decisions.md](decisions.md)) : aucune écriture Gmail sans
  validation explicite (`mode: reel`) — en dry-run, les écritures de libellés sont journalisées
  (tracing Studio), non exécutées.
- **Règle de véracité** : une synthèse rejetée n'est jamais restituée telle quelle ; le rejet est
  journalisé avec son motif et le run s'arrête.
- **Observabilité** : exécutions Studio natives (statuts horodatés, historique, timeline live,
  traces OTel par span avec entrée/sortie/latence/tokens/statut) + métriques de run (dates,
  durées, tokens entrée/sortie/cache) persistées dans le rapport final Postgres — voir
  [conception.md](conception.md) §9.
- **Normalisation des libellés** : NFC, alphabet latin étendu (accents français), ≤ 225
  caractères, préfixe `Agent/` — [decisions.md](decisions.md).
- **Configuration administrateur** (D13) : secrets → Secrets Manager/onglet Secrets de l'app ;
  env runtime par module → Studio sans redéploiement ; fichiers du dépôt → commit +
  `mistral deploy` ; registre de libellés et paramètres ajustables → tables Postgres + UI admin de
  l'app (auth plateforme).
- **Purge et rétention** (D14) : run de purge planifié (workflow séparé, hebdomadaire) supprimant
  en Postgres les checkpoints/rapports détaillés des runs terminés de plus de
  `retention_runs_jours` et l'historique de config au-delà ; agrégats (résumés, métriques tokens)
  conservés ; libellés Gmail jamais purgés par l'app ; côté plateforme : traces 30 j (redactées),
  historiques d'exécution purgés à la rétention du namespace, sessions d'agents annulées à la fin
  de chaque run.

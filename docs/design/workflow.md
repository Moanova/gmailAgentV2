# Workflow général de la v2 — Schéma Mermaid

Ce document matérialise le pipeline décrit dans [conception.md](conception.md) sous forme de
diagramme Mermaid. Il distingue les **phases agentiques** (conversation LLM + outils Gmail) des
**phases programmatiques** (code déterministe : validation, orchestration), et situe chaque action
dans son **environnement** : Mistral Studio (app hébergée), serveur Gmail, environnement local.

> **Périmètre v2** : run de tri unique. Le run de suppression T+24h (corbeille `TRASH`) de la v1
> est **supprimé** — aucune écriture de suppression n'existe en v2.

## Légende

| Forme / couleur | Signification |
| --- | --- |
| 🔷 Nœud bleu (bordure bleue) | **Phase agentique** : conversation avec un agent (LLM + outils Gmail) |
| 🟩 Nœud vert (bordure verte) | **Phase programmatique** : code déterministe (validation, orchestration, agrégation) |
| Losange | **Passage conditionnel** : la validation décide de la suite |
| Ligne pleine `ok` | Passage à l'étape suivante |
| Ligne pleine `rejet` | Interruption du run, journalisation du motif, statut `echec_technique` |
| Sous-graphes | **Environnements** : Mistral Studio (hébergé), serveur Gmail, local |

## Diagramme

```mermaid
flowchart TD
    subgraph STUDIO["Mistral Studio — app hébergée (API Python + Postgres + agents + workflows)"]
        direction TB
        T0(["Trigger / webhook<br/>run de tri périodique"]):::prog
        A0(["Démarrage du run<br/>run_id, checkpoint initial (Postgres)"]):::prog
        A1[/"Étape 1 — Lecture spam<br/>conversation agent spam (LLM + outils Gmail)"/]:::agent
        A2{"Étape 2 — Validation spam<br/>cohérence, authenticité, complétude"}:::prog
        A3[/"Étape 3 — Lecture non lus<br/>conversation agent classification (LLM + outils Gmail)"/]:::agent
        A4{"Étape 4 — Validation classification<br/>IDs, complétude, empreintes recalculées (C6)"}:::prog
        A5["Étape 5 — Dédoublonnage<br/>(à arbitrer en phase 1 ; no-op en v1)"]:::prog
        A6["Étape 6 — Agrégation et restitution<br/>rapport final JSON, checkpoint final (Postgres)"]:::prog
        A7(["Fin du run"]):::prog
        RJ[/"Journalisation du motif de rejet (tracing Studio)<br/>arrêt du run — statut echec_technique"/]:::prog
        DB[("Postgres<br/>checkpoints + état des runs")]:::prog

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
        A0 -. "checkpoint" .-> DB
        A6 -. "checkpoint final" .-> DB
    end

    subgraph GMAIL["Serveur Gmail — API (via connecteur Studio)"]
        direction TB
        G1[/"Lecture : search_threads, get_thread,<br/>get_message, list_labels"/]
        G2[/"Écriture de libellés uniquement : label_message<br/>(Agent/traité, catégorie, Agent/valide-spam,<br/>retrait SPAM, remise INBOX) — jamais de suppression"/]
        G3[("État persistant : libellés Agent/*<br/>+ SPAM / INBOX (système)")]

        G1 --> G3
        G2 --> G3
    end

    subgraph LOCAL["Environnement local — UI Qt (PySide6, src/main.py)"]
        direction TB
        L0[/"Supervision : rapports de runs et historique<br/>via l'API de l'app hébergée<br/>(aucune écriture Gmail directe)"/]
    end

    A1 -->|"appels outils via connecteur"| G1
    A3 -->|"appels outils via connecteur"| G1
    A2 -->|"recalcul empreintes, lecture API"| G1
    A4 -->|"recalcul empreintes, lecture API"| G1
    A2 -->|"libellés (dry-run : journalisé seulement)"| G2
    A4 -->|"libellés (dry-run : journalisé seulement)"| G2
    A6 -->|"rapport de run"| L0
    L0 -->|"consultation API de l'app"| A6

    classDef agent fill:#dbeafe,stroke:#1d4ed8,stroke-width:2px,color:#1e3a8a;
    classDef prog fill:#dcfce7,stroke:#15803d,stroke-width:2px,color:#14532d;
```

## Lecture du schéma

### Run de tri (unique run v2)

| # | Étape | Type | Environnement | Condition de passage à la suivante |
| --- | --- | --- | --- | --- |
| 0 | Déclenchement (trigger/webhook) + démarrage du run, checkpoint initial Postgres | Programmatique | Mistral Studio | Toujours (création du `run_id`) |
| 1 | Lecture spam — conversation agent spam | **Agentique** | Studio + serveur Gmail | Synthèse produite (quel que soit le statut) |
| 2 | Validation spam | Programmatique | Studio (+ libellés Gmail) | `ok` si statut cohérent, IDs authentifiés, synthèse complète ; `rejet` sinon. Si `aucun_message` : `Agent/spam-confirme` sur les messages lus laissés en spam (idempotence). Si `deplaces` : `Agent/valide-spam` + `Agent/traité`, retrait SPAM, remise INBOX |
| 3 | Lecture non lus — conversation agent classification (`is:unread -label:"Agent/traité"`) | **Agentique** | Studio + serveur Gmail | Validation spam passée (ordre imposé : spam avant classification) |
| 4 | Validation classification | Programmatique | Studio (+ libellés Gmail) | `ok` si cohérence + authenticité + complétude + empreintes recalculées conformes ; `rejet` sinon. Application catégorie + `Agent/traité` |
| 5 | Dédoublonnage — à arbitrer en phase 1 (no-op en v1, D46) | Programmatique | Studio | Validation classification passée |
| 6 | Agrégation et restitution (rapport final JSON, checkpoint final) | Programmatique | Studio | Dédoublonnage terminé |
| 7 | Fin du run | Programmatique | Studio | — |

### Environnements des actions

| Environnement | Rôle | Actions |
| --- | --- | --- |
| **Mistral Studio** (hébergé) | App déployée : orchestration (workflow), agents LLM (inférence native), validations C1–C6, Postgres (checkpoints), tracing, Secrets Manager, triggers | Orchestration du run, conversations agentes, validations, checkpoints, rapport final |
| **Serveur Gmail** | Boîte de l'utilisateur, accessible via le connecteur Studio (consentement délégué au connecteur) | Lectures (`search_threads`, `get_thread`, `get_message`, `list_labels`) ; **écritures de libellés uniquement** (`label_message`) — aucune suppression, aucun envoi |
| **Local** (poste de travail) | UI Qt PySide6 (`src/main.py`) | Supervision : rapports de runs, historique via l'API de l'app — aucune écriture Gmail directe |

## Mécanismes transverses (non représentés pour la lisibilité)

- **Reprise sur incident** : à chaque étape validée, un checkpoint est persisté dans Postgres ;
  les workflows Studio reprennent après crash. L'idempotence est en outre garantie par les
  requêtes construites depuis le registre de libellés (classification
  `is:unread -label:"Agent/traité"`, spam `in:spam -label:"Agent/spam-confirme"`).
- **Retry sur erreur transitoire** : chaque phase agentique est retentée (3 tentatives, backoff
  exponentiel avec jitter, base 2 s) sur les erreurs 429/5xx (inférence Mistral et outils Gmail).
- **Garde-fou anti-boucle** : plafonds d'appels d'outils et de lectures ; au-delà, abandon
  propre du run.
- **Périmètre de recherche imposé par le code** (D54 v1) : la requête exécutée par
  `search_threads` est toujours celle fournie par l'orchestrateur ; une dérive est substituée et
  journalisée.
- **Dry-run par défaut (règle E)** : aucune écriture Gmail sans validation explicite — en
  dry-run, les écritures de libellés sont journalisées (tracing Studio), non exécutées.
- **Règle de véracité** : une synthèse rejetée n'est jamais restituée telle quelle ; le rejet est
  journalisé avec son motif et le run s'arrête.

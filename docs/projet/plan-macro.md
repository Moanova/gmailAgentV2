# Plan macro — Implémentation de gmailAgent v2 (app hébergée sur Mistral Studio)

Ce document consigne le plan de niveau macro pour l'implémentation de la v2, au regard du
workflow décrit dans [docs/design/workflow.md](../design/workflow.md) et de la spécification
[docs/design/conception.md](../design/conception.md). Suivi détaillé des tâches :
[kanban.md](kanban.md).

## 1. Principes directeurs (repris de la v1, adaptés Studio)

- **Registre de libellés** : clé logique → libellé physique, stocké en **Postgres** (table
  `libelles`, historique `config_history`), seed initial embarqué dans le dépôt
  (`config/labels.yaml`), modifiable à chaud via l'UI admin de l'app (D13) ; normalisation NFC,
  alphabet latin étendu (D6) ; jamais de nom physique en dur dans le code ni dans les prompts ;
  `enum` des schémas JSON construits dynamiquement depuis le registre ; renommage de libellé via
  endpoint admin dédié (équivalent `migrate-labels` v1).
- **Dry-run par défaut (règle E)** dès les premières phases ; passage en réel explicite
  (`mode: reel`, D9).
- **Validation avant toute écriture** : C1–C6
  ([docs/architecture/validation.md](../architecture/validation.md)) ; un rejet interrompt le
  run (`echec_technique`), est journalisé avec son motif et n'est jamais restitué tel quel.
- **Moindre privilège** : allow-list d'outils (`search_threads`, `get_thread`, `get_message`,
  `label_message`, `list_labels`) ; aucune suppression, aucun envoi ; UNREAD jamais retiré ;
  périmètre de la requête `search_threads` imposé par le code (D54).
- **Un seul run de tri** : spam (étapes 1–2) avant classification (étapes 3–4), tous les non lus
  en une seule exécution (D10) ; dédoublonnage (étape 5) **hors périmètre initial** (D8, stub) ;
  étape 6 = rapport final + métriques + résumé, exposés par l'API et le frontend web (D12).

## 2. Arborescence visée du projet

```
gmailAgentV2/
├── AGENTS.md / README.md / SESSIONS.md / BLOCKERS.md
├── pyproject.toml / uv.lock / .python-version / .env.example   # outillage du dépôt (uv)
├── mistral.json                  # déclaration de l'app (modules, capabilities)
├── apps/
│   ├── web/                      # capability tanstack-start : frontend de supervision (D1)
│   ├── api/                      # capability fastapi : API (runs, rapports, admin)
│   └── worker/                   # capability workflows : run de tri + run de purge
│   └── (postgres)                # capability postgres : BDD applicative (D2)
├── config/                       # seed embarqué dans le déploiement (labels.yaml, settings.yaml)
├── src/ tests/                   # outillage et tests du dépôt (alignement D1 en phase 1, B3)
├── .github/workflows/ci.yml      # CI : uv sync --locked, compileall, pyflakes, pytest
└── docs/                         # design/ architecture/ projet/ (ce plan, kanban, tasks/) test/
```

> L'alignement d'`AGENTS.md`/`pyproject.toml` (UI Qt initialement prévue) avec la décision D1
> (frontend web Studio) est un point ouvert de phase 1 (B3).

## 3. Macro-phases

| Phase | Contenu | Éléments du workflow couverts | Sortie concrète |
| --- | --- | --- | --- |
| **1. Fondations de l'app Studio** | scaffolding `mistral init --preset app` (web `tanstack-start`, API FastAPI, Postgres, worker workflows, capability `observability`), dépôt GitHub, Dockerfiles des modules, premier `mistral deploy` manuel, secrets (Secrets Manager / onglet Secrets par module), env de dev local (`uv` + `mistral dev`), CI GitHub Actions | infrastructure (hors schéma) | app déployée par commit et qui répond |
| **2. Contrats et validation** | modèles Pydantic + enveloppe `meta` (`run_id`, `etape`, `agent`, `timestamp`), schémas JSON stricts construits dynamiquement depuis le registre, validation C1–C6 + `extraire_json` + empreintes (normalisation NFC), tests unitaires | contrats des étapes 1–4 et 6 | tout échange inter-étapes typé et testé |
| **3. Registre de libellés et configuration** | schéma Postgres (`libelles`, `settings`, `config_history`, `runs`, `checkpoints`, `rapports`, `metriques`) + migrations + seed depuis le dépôt, résolution runtime clé → `labelId` via `list_labels` (cache par run, création si absent), API/UI admin de configuration (édition + historique + migration de libellés, D13) | configuration transversale | registre servi par l'app, modifiable par l'administrateur |
| **4. Connecteur Gmail et couche outils** | enregistrement du connecteur Gmail (consentement délégué), allow-list des 5 outils côté worker, substitution de la requête `search_threads` (D54), dry-run journalisé (règle E), plafonds anti-boucle, cache `list_labels` par run | échanges Studio ↔ Gmail (G1/G2) | couche outils testée (mocks) ; aucune écriture en dry-run |
| **5. Agents managés** | définitions des agents spam et classification versionnées dans le dépôt (prompts, sortie structurée strict, enums dynamiques), `agents deploy`, sessions one-shot par run + cancel en fin de run, retry 3 tentatives backoff + jitter | étapes 1 et 3 (phases agentiques) | 2 agents déployés et appelables depuis le worker |
| **6. Workflow d'orchestration du run** | workflow durable : étapes 0–2 (spam), 3–4 (classification), 5 (stub, hors périmètre), 6 (rapport final + métriques + résumé) ; checkpoints Postgres ; rejets → `echec_technique` ; input normalisé `{ mode, run_id? }` ; écritures de libellés ; interruption propre + reprise | nœuds A0–A7, RJ, INT, DB | run de tri bout en bout en dry-run |
| **7. API et persistance** | endpoints `GET /runs`, `GET /runs/{run_id}/rapport`, `POST /runs` (lancer un run, `mode`), `POST /runs/{run_id}/cancel` ; métriques par run (dates, durées, tokens entrée/sortie/cache — D5) dans le rapport persisté | API ↔ Postgres | historique des runs servable en lecture seule |
| **8. Frontend web de supervision** | `tanstack-start` : historique des runs, détail d'un run (rapport + résumé), lancement manuel d'un run (`mode`), interruption d'un run en cours, page admin de configuration | WEB ↔ API | UI de supervision fonctionnelle |
| **9. Transverses opérationnels** | triggers/schedules (remplacement du cron local, politique d'overlap), run de purge planifié (D14), observabilité (capability `observability`, redaction des traces — B6, métriques par run), sécurité (règle E, moindre privilège) | T0, purge, observabilité | exécution périodique autonome + purge + supervision |
| **10. Tests et recette** | plan de tests + TU/TI rejoués dans le nouvel environnement (mocks connecteur/agents, dry-run), critères d'acceptation, **dry-run réel d'abord, puis petit périmètre réel** (règle E), validation utilisateur | tout le schéma | v2 validée en conditions réelles |

## 4. Ordre de développement

1 → 2 → 3 → 4 → 6 (squelette : un run vide qui tourne de bout en bout en dry-run) → 5 (agents :
**classification d'abord** — pattern le plus complet : enums dynamiques + C6/empreintes — puis
spam ; l'ordre **d'exécution** du run reste spam → classification, imposé par
[workflow.md](../design/workflow.md)) → 7 → 8 → 9 → 10.

L'étape 5 du workflow (dédoublonnage) est hors périmètre initial (D8) : aucun développement, le
stub reste en place ; ses fondations (normalisation + empreintes, recalcul C6) sont posées en
phase 2 et réutilisables telles quelles lors d'une reprise ultérieure.

## 5. Précautions transverses

- dry-run dès les phases 4/6 ; aucune écriture Gmail sans `mode: reel` explicite ;
- validation C1–C6 avant toute écriture de libellé (recalcul C6 depuis la lecture API réelle,
  avant écriture) ;
- retry 3 tentatives, backoff exponentiel avec jitter (base 2 s) sur 429/5xx (inférence et
  outils Gmail) ;
- plafonds anti-boucle (appels d'outils, lectures) comme **gardes** ; aucun plafond de périmètre
  par run (D10) — contraintes documentées : `execution_timeout`, historique borné (continue-as-new),
  2 Mo I/O par exécution ;
- un run interrompu (`cancel`/`terminate`, D11) puis relancé ne retraite pas les étapes validées
  (checkpoints Postgres + idempotence par requêtes construites depuis le registre) ;
- traces redactées côté client par défaut, rétention 30 j (B6 à vérifier en phase 1) ; purge
  Postgres planifiée selon `retention_runs_jours` (D14) ; libellés Gmail jamais purgés par l'app.

## 6. Références

- [docs/design/workflow.md](../design/workflow.md) — schéma du run et environnements
- [docs/design/conception.md](../design/conception.md) — spécification v2
- [docs/design/decisions.md](../design/decisions.md) — règles et décisions (D1–D14)
- [docs/architecture/validation.md](../architecture/validation.md) — C1–C6 canonique
- Suivi des tâches : [kanban.md](kanban.md) ; plan macro v1 (dépôt `gmailAgent`) pour la structure

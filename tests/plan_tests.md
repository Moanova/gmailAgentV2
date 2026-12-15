# Plan de tests — gmailAgentV2

Document de consolidation et de traçabilité, rédigé en phase 10 (TSK27, 15/12/2026).
Les tests ont été écrits **par tâche, en TDD** (chaque tâche du [kanban](../docs/projet/kanban.md)
imposait ses tests avant le code) ; ce document les recense tels qu'ils existent réellement
(audit de couverture), il ne décrit pas un plan idéalisé.

État au 15/12/2026 : **118 tests pytest au vert** (périmètre CI), 177 au total en incluant les
packages hors CI ; front : 54/62 `bun test` (8 échecs préexistants du scaffolding, voir plus bas).

## Conventions

- **Aucun appel réseau** : le connecteur Gmail est un faux (`FauxOutils` in-memory), les
  agents managés sont mockés (`FauxAppels` / `ServiceAgents` de test), la base est un SQLite
  in-memory (`StaticPool`).
- **Dry-run (règle E)** : testé à chaque niveau — aucune écriture Gmail en dry-run, écritures
  journalisées (`journal_dry_run`) ; le mode `reel` est testé contre le faux.
- **Secrets** : aucun en test ; aucune clé API requise.
- **Workflows** : testés par découverte (`discover_all_workflows_in_package`) et délégation
  d'activité (monkeypatch), conformément à la règle sandbox Temporal (imports lourds dans le
  corps des activités).

## Commandes de qualité et résultats constatés (15/12/2026)

| Commande | Résultat |
| --- | --- |
| `uv run --all-packages --locked --no-sync python -m pytest tests apps/api/tests apps/worker/tests packages/py/contracts/tests packages/py/validation/tests packages/py/db/tests/test_app_seed.py packages/py/labels/tests packages/py/agents_def/tests -q --ignore=apps/api/tests/test_metrics.py` | **118 passed** |
| idem + `packages/py/cli/tests packages/py/env/tests packages/py/utils/tests apps/agent/tests` | **177 passed** |
| `python -m pyflakes apps/api/src apps/worker/src` | OK |
| `cd apps/web && bun test` | 54 pass / 8 fail / 1 erreur sur 62 — **échecs préexistants du scaffolding** (`root-screens.test.tsx`, `test/setup.test.tsx`, vérifiés indépendants du code métier) ; `src/runs` + `src/admin` : 12/12 OK |
| `cd apps/web && bun run build` | OK |

`apps/api/tests/test_metrics.py` (9 tests) est exclu du périmètre CI (`--ignore`) : il exige un
collecteur OTLP local, hors périmètre de la CI GitHub Actions.

## Recensement par fichier (périmètre CI, 118 tests)

| Fichier | Nb | Portée | Tâches |
| --- | --- | --- | --- |
| `tests/test_observability_config.py` | 2 | runtime observability installé ; redaction client-side (B6) : email + bearer token redactés avant export, attributs sûrs intacts | TSK02, TSK26 |
| `apps/api/tests/test_admin.py` | 5 | API admin config (édition + historique + migration libellés) | TSK13 |
| `apps/api/tests/test_runs.py` | 6 | `GET /runs` (+ métriques D5), `GET /runs/{id}/rapport`, `POST /runs` (mode défaut dry-run, mode invalide), `POST /runs/{id}/cancel` | TSK21, TSK26 |
| `apps/api/tests/test_routes.py` + découverte/scaffolding (7 fichiers) | 26 | routes, gateway token, hooks postgres, découverte routeurs | TSK02–TSK05 |
| `apps/worker/tests/test_run_tri.py` | 6 | orchestration étapes 0–6, checkpoints, rejet C6 → `echec_technique`, dry-run vs reel, **durée réelle persistée (D5)** | TSK18–TSK20, TSK26 |
| `apps/worker/tests/test_workflow_run_tri.py` | 2 | découverte workflow `run-tri`, délégation activité | TSK24 |
| `apps/worker/tests/test_tools.py` | 7 | couche outils : allow-list, dry-run journalisé, plafonds, cache `list_labels` | TSK15 |
| `apps/worker/tests/test_ecritures_libelles.py` | 3 | écritures de libellés idempotentes (D13) | TSK19 |
| `apps/worker/tests/test_agents_client.py` | 4 | sessions one-shot + cancel en `finally`, retry 3x backoff+jitter sur 429/5xx | TSK17 |
| `apps/worker/tests/test_purge.py` | 4 | purge checkpoints/rapports hors rétention (agrégats conservés), historique config, workflow `purge` | TSK25 |
| `apps/worker/tests/test_graceful_shutdown.py` + `test_repeated_stop_signals.py` | 4 | arrêt propre du worker (SIGTERM/SIGINT) | TSK24 |
| `packages/py/contracts/tests/` | 14 | modèles Pydantic stricts, enveloppe `meta`, schémas JSON dynamiques, `SyntheseEtape`, `RapportFinal` | TSK08, TSK09 |
| `packages/py/validation/tests/test_validation.py` | 17 | `extraire_json`, `valider_synthese` C1–C6, NFC, empreintes SHA-256, recalcul C6 | TSK10 |
| `packages/py/labels/tests/test_resolveur.py` | 7 | résolution clé → labelId, cache par run, création si absent, NFC | TSK12 |
| `packages/py/db/tests/test_app_seed.py` | 6 | schéma Postgres (7 tables), migration, seed idempotent depuis `config/*.yaml` | TSK11 |
| `packages/py/agents_def/tests/test_definitions.py` | 5 | définitions agents (prompts, schéma strict, enums dynamiques) | TSK16 |

Hors périmètre CI mais exécutés : `packages/py/cli/tests` (6), `packages/py/env/tests` (5),
`packages/py/utils/tests` (25, dont clients Mistral et redaction `dedicated`/`global`),
`apps/agent/tests` (14).

## Couverture par critère transverse

- **Dry-run / règle E** : `test_tools.py`, `test_ecritures_libelles.py`, `test_run_tri.py` (journal dry-run, aucune écriture ; mode reel exécuté contre le faux) ✔
- **Rejets C1–C6** : `test_validation.py` (unitaires) + `test_run_tri.py` (rejet → `echec_technique` + `etape_fautive`) ✔
- **Interruption / reprise** : `interrompre_run` + cancel API (`test_runs.py`), checkpoints + reprise depuis checkpoint (`test_run_tri.py`), arrêt propre worker (2 fichiers shutdown) ✔
- **Purge (D14)** : `test_purge.py` — runs terminés hors rétention, agrégats conservés, historique de config ✔
- **Idempotence écritures de libellés** : `test_ecritures_libelles.py` ✔
- **Allow-list outils / plafonds anti-boucle** : `test_tools.py` ✔
- **Redaction client-side (B6)** : `tests/test_observability_config.py` ✔
- **Métriques par run (D5)** : persistance durée réelle (`test_run_tri.py`) + exposition API (`test_runs.py`) ✔
- **Registre de libellés** : aucun nom physique en dur ; résolution testée (`test_resolveur.py`), seed testé ✔

## Hors périmètre des tests automatisés

Recette en conditions réelles sur la boîte Gmail (dry-run réel avec `MISTRAL_API_KEY`, puis
petit périmètre `mode: reel`, règle E) : **TSK28**, effectuée par l'utilisateur — critères dans
[docs/test/acceptation.md](../docs/test/acceptation.md).

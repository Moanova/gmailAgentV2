# Critères d'acceptation — gmailAgentV2

Critères de sortie par phase du [plan macro](../projet/plan-macro.md), avec l'état de validation.
Document adapté de la v1 (`gmailAgent/docs/test/acceptation.md`). La validation utilisateur
s'effectue en dry-run réel sur la boîte Gmail, puis sur un petit périmètre `mode: reel` — règle E
(TSK28).

## Par phase

| Phase | Critère de sortie | État au 15/12/2026 |
| --- | --- | --- |
| 1. Fondations | app Studio déployée par commit et qui répond ; secrets en Secrets Manager ; env dev local documenté ; CI GitHub Actions verte sur PR dev→main | ✔ (TSK01–TSK07) |
| 2. Contrats et validation | tout échange inter-étapes typé (Pydantic strict, enveloppe `meta`) et testé ; schémas JSON stricts dynamiques depuis le registre ; validation C1–C6 + empreintes NFC/SHA-256 | ✔ (TSK08–TSK10) |
| 3. Registre de libellés et configuration | schéma Postgres + migration + seed depuis le dépôt ; résolution clé → `labelId` (cache par run, création si absent) ; API/UI admin de configuration avec historique | ✔ (TSK11–TSK13) |
| 4. Connecteur Gmail et couche outils | allow-list des outils côté worker, dry-run journalisé (règle E), plafonds anti-boucle, substitution de la requête `search_threads` (D54) | ✔ (TSK14–TSK15) |
| 5. Agents managés | définitions versionnées dans le dépôt, sessions one-shot par run + cancel en fin de run, retry 3x backoff+jitter ; déploiement des agents managés | ✔ code (TSK16–TSK17) ; déploiement effectif des agents managés en attente (hors dépôt app) |
| 6. Workflow d'orchestration | run de tri bout en bout en dry-run (étapes 0–6), checkpoints Postgres, rejets → `echec_technique`, écritures de libellés idempotentes, interruption propre + reprise | ✔ (TSK18–TSK20) |
| 7. API et persistance | `GET /runs`, `GET /runs/{run_id}/rapport`, `POST /runs`, `POST /runs/{run_id}/cancel` ; métriques par run (D5) exposées | ✔ (TSK21, TSK26) |
| 8. Frontend web | historique des runs, détail d'un run, lancement manuel (`mode`), interruption, page admin | ✔ (TSK22–TSK23) |
| 9. Transverses opérationnels | schedules cron (run-tri, purge en pause), purge planifiée (D14), observabilité (redaction B6 vérifiée côté client, métriques par run, rétention traces 30 j native) | ✔ (TSK24–TSK26) |
| 10. Tests et recette | plan de tests consolidé ([tests/plan_tests.md](../../tests/plan_tests.md)) + TU/TI rejoués (118 passed périmètre CI) ; **dry-run réel puis petit périmètre reel (règle E)** ; validation utilisateur | 🔄 TSK27 fait ; recette réelle = TSK28 (à venir) |

## Transverses (toutes phases)

- **Dry-run par défaut (règle E)** : aucune écriture Gmail sans `mode: reel` ; en dry-run les
  écritures sont journalisées.
- **Moindre privilège** : allow-list des 5 outils Gmail côté worker ; corbeille uniquement,
  jamais de suppression définitive.
- **Registre de libellés** : aucun nom de libellé physique en dur dans le code ni les prompts
  (clés logiques, `config/labels.yaml`).
- **Véracité** : synthèses validées programmatiquement (C1–C6, recalcul C6 depuis la lecture API
  réelle avant toute écriture) ; un rejet interrompt le run proprement (`echec_partiel` +
  `etape_fautive`).
- **Idempotence** : requêtes construites depuis le registre + checkpoints + `_ecrire_libelles`
  idempotent.
- **Redaction des traces (B6)** : client-side par défaut (`RedactingSpanExporter`), rétention
  30 j native Studio ; lecture Studio réservée org Enterprise.
- **Purge (D14)** : checkpoints/rapports des runs terminés hors `retention_runs_jours` +
  historique de config ; agrégats (métriques, runs) conservés ; libellés Gmail jamais purgués.
- **Qualité** : `pytest` (118 passed périmètre CI), `pyflakes apps/api/src apps/worker/src`,
  `bun test` (métier 12/12 ; 8 échecs préexistants du scaffolding), `bun run build`.

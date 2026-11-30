# BLOCKERS.md — blocages non résolus

Blocages ouverts à date de la séance du 30/11/2026 (revue des retours sur `conception.md`).

| # | Blocage | Impact | Piste / propriétaire |
| --- | --- | --- | --- |
| B1 | Tier d'organisation Mistral inconnu : le Trace Explorer complet (recherche/filtrage des traces, rétention 30 j) et les évaluations requièrent une **organisation Enterprise** + rôle Observability Viewer | Observabilité avancée des traces (tokens par span) éventuellement indisponible | Contourné par conception : métriques par run (dates, durées, tokens entrée/sortie/cache) persistées dans le rapport final Postgres (décision D5). À confirmer côté compte Studio — utilisateur |
| B2 | Apps en **public preview** + plan incluant les Apps requis (hors Free) | API/comportement susceptibles d'évoluer ; coût | À confirmer côté compte/plan — utilisateur |
| B3 | `AGENTS.md` et `pyproject.toml` encore alignés sur l'UI Qt locale (PySide6, lancement `.venv/bin/python src/main.py`, tests offscreen) alors que la décision D1 retient le frontend web Studio | Incohérence doc vs conception retenue | Alignement en phase 1, après validation utilisateur de D1 |
| B4 | Pages `docs.mistral.ai/studio/apps/how-it-works` et `/apps/quotas` non lisibles depuis le bac à sable (accès automatisé bloqué) | Quotas exacts des Apps non vérifiés depuis la séance | À consulter manuellement en phase 1 (scaffolding `mistral init --preset app`) |

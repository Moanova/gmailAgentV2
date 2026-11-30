# BLOCKERS.md — blocages non résolus

Blocages ouverts à date de la séance du 30/11/2026 (revue des retours sur `conception.md`).

| # | Blocage | Impact | Piste / propriétaire |
| --- | --- | --- | --- |
| B1 | Tier d'organisation Mistral inconnu : le Trace Explorer complet (recherche/filtrage des traces, rétention 30 j) et les évaluations requièrent une **organisation Enterprise** + rôle Observability Viewer | Observabilité avancée des traces (tokens par span) éventuellement indisponible | Contourné par conception : métriques par run (dates, durées, tokens entrée/sortie/cache) persistées dans le rapport final Postgres (décision D5). À confirmer côté compte Studio — utilisateur |
| B2 | Apps en **public preview** + plan incluant les Apps requis (hors Free) | API/comportement susceptibles d'évoluer ; coût | À confirmer côté compte/plan — utilisateur |
| B3 | `AGENTS.md` et `pyproject.toml` encore alignés sur l'UI Qt locale (PySide6, lancement `.venv/bin/python src/main.py`, tests offscreen) alors que la décision D1 retient le frontend web Studio | Incohérence doc vs conception retenue | Alignement en phase 1, après validation utilisateur de D1 |
| B4 | Pages `docs.mistral.ai/studio/apps/how-it-works` et `/apps/quotas` non lisibles depuis le bac à sable (accès automatisé bloqué) | Quotas exacts des Apps non vérifiés depuis la séance | À consulter manuellement en phase 1 (scaffolding `mistral init --preset app`) |
| B5 | Rétention exacte côté plateforme non documentée publiquement : historiques d'exécution des workflows (rétention du namespace Temporal), logs runtime des modules (`mistral apps logs`), sessions d'agents managés terminées | La politique de purge D14 s'appuie sur ces rétentions natives ; seule la purge Postgres (nôtre) est certaine | À confirmer dans la console Studio / avec le support en phase 1 ; la purge applicative (Postgres) couvre le besoin indépendamment |
| B6 | ZDR (zero data retention) exclu des produits stateful (agents, sessions, traces) ; les traces envoyées à l'observabilité sont redactées client-side par défaut et retenues 30 j | Le contenu des messages transite dans les traces (inputs/outputs) malgré la redaction par défaut | Vérifier en phase 1 la configuration de redaction appliquée à nos spans (page Data redaction) et le tier Enterprise pour le Trace Explorer |

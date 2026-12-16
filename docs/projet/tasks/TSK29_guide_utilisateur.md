# TSK29 — Guide utilisateur minimal (README) (fiche)

Passage en **En cours** le 15/12/2026 (créée à la demande de l'utilisateur, traitée avant la
clôture de TSK28). Dépend de : aucune.

## Objectif

Guide minimal pour un premier projet d'app déployée dans Mistral Studio : fonctionnement de
l'environnement Studio, utilisation de l'UI du projet, lancement des commandes de tests
unitaires — quelques paragraphes dans le README.

## Sous-tâches

- [x] Nouvelle section README « Guide utilisateur — Studio et l'UI du projet » :
  - environnement Studio (app, modules api/web/postgres/worker, déploiement par commit,
    builds/logs/Secrets dans la console, URL de production) ;
  - UI du projet : `/runs/` (historique + lancement, dry-run par défaut), `/runs/<run_id>`
    (rapport + métriques), `/admin` (configuration) ;
  - commandes de tests unitaires (pytest, pyflakes, bun test/build) + renvoi vers
    `tests/plan_tests.md` et la commande CI complète.
- [x] Kanban : TSK29 créée directement en En cours, phase 10.

## Historique

- 15/12/2026 : créée et rédigée en une fois (documentation seule, aucun code). Commit local.
- 16/12/2026 : **En cours → En revue** (rattrapage kanban : tâche implémentée et testée, en attente de validation utilisateur).

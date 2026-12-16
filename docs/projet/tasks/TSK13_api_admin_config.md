# TSK13 — API admin de configuration (fiche)

Passage en **En cours** le 15/12/2026. Dépend de : #TSK11, #TSK12 (En revue).

## Objectif

Édition des libellés et settings avec historique (`config_history`), endpoint de migration de
libellés (équivalent `migrate-labels` v1), rétention de purge paramétrable (D13, D14) ; protégé par
l'auth plateforme.

## Sous-tâches

- [x] **Tests d'abord** (TDD) : 5 tests (`test_admin.py`, SQLite StaticPool, faux caller credential)
- [x] Service `api/admin/service.py` : CRUD libelles/settings + écriture `config_history` à chaque
  modif, `migrer_libelle` (update_label Gmail + table + historique), validations (pattern clé,
  préfixe `Agent/`, ≤225, NFC)
- [x] Routes `api/routers/api/admin/` (file-based routing, groupe `admin` avec `dependencies`
  caller-requis → 401 sans session plateforme) : GET/PUT libelles, POST migrer, GET/PUT settings,
  GET config-history — toutes avec `response_model` typé
- [x] 5 tests passés ; suite complète **87 passed** ; pyflakes/compileall OK
- [x] Kanban : TSK11/TSK12/TSK15 → En revue, TSK13 → En cours ; commit local puis push

## Journal

- 15/12/2026 : TDD. Pièges résolus : nom de fichier `route.py` (sinon segment d'URL en trop),
  SQLite in-memory multi-thread → `StaticPool` + `check_same_thread=False`, auth caller simulée
  en test via `install_caller_credentials`.

## Historique

- 15/12/2026 : À faire → **En cours**.
- 16/12/2026 : **En cours → En revue** (rattrapage kanban : tâche implémentée et testée, en attente de validation utilisateur).

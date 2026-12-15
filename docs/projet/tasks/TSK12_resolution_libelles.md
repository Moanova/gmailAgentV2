# TSK12 — Résolution runtime des libellés (fiche)

Passage en **En cours** le 15/12/2026. Dépend de : #TSK11, #TSK14, #TSK15.

## Objectif

Clé logique → `labelId` via `list_labels` (cache par run, création si absent), normalisation
NFC à la lecture (D6).

## Sous-tâches

- [x] **Tests d'abord** (TDD) : 7 tests avec `FauxListage` (mock)
- [x] Package `labels` : `ResolveurLibelles(registre, listage, run_id)` — `resoudre(cle)`
  avec cache par run, `list_labels` puis `creer_label` si absent, NFC à la lecture,
  `resoudre_systeme` (SPAM/INBOX en dur ASCII) ; validations : pattern clé logique, préfixe
  `Agent/` obligatoire pour les libellés non système
- [x] 7 tests passés ; suite complète **82 passed** ; pyflakes/compileall OK
- [x] CI/AGENTS.md : cible `packages/py/labels/tests` ajoutée
- [x] Kanban : TSK12 → En cours, dépendance #TSK15 ajoutée ; commit local (push sur instruction)

## Journal

- 15/12/2026 : TDD. Le listage/création passe par le Protocol `ListageLibelles` (branché sur
  la couche outils TSK15 en prod). Ordre TSK15 → TSK12 acté.

## Historique

- 15/12/2026 : À faire → **En cours**.

# TSK10 — Validation C1–C6 + empreintes + TU (fiche)

Passage en **En cours** le 15/12/2026. Dépend de : #TSK08, #TSK09.

## Objectif

`collecter_ids_reels`, `valider_synthese` (C1–C6 selon `docs/architecture/validation.md`),
`extraire_json`, normalisation NFC + empreintes SHA-256, recalcul C6 depuis lecture réelle ;
tests unitaires.

## Sous-tâches

- [x] **Tests d'abord** (TDD) : 17 tests dans `packages/py/validation/tests/test_validation.py`
- [x] Package `validation` : `normaliser_texte` (NFC), `normaliser_message_id_rfc`,
  `empreinte_sha256` (triplet expéditeur/sujet/corps, joint par `\n`, NFC), `extraire_json`
  (pur/fenced/embedded), `collecter_ids_reels` (args + résultats des appels d'outils),
  `valider_synthese` (C1–C6 format), `recalculer_c6` (recalcul depuis `LecteurMessages`,
  rejet si écart, avant écriture)
- [x] 17 tests validation + 14 contracts = 31 ; suite complète **62 passed** ; pyflakes OK
- [x] `uv.lock` (membre validation + source workspace `contracts` explicite — collision nom PyPI) ;
  cibles pytest CI/AGENTS.md incluent `packages/py/validation/tests`
- [x] Kanban TSK10 → En cours ; commit local (push sur instruction)

## Journal

- 15/12/2026 : TDD respecté. Recalcul C6 modélisé via Protocol `LecteurMessages` (le connecteur
  Gmail Studio branché en phase 4). Forme reprise de la v1 (`agent_validation.py`,
  `agent_dedup.py`, recalcul orchestrateur).

## Historique

- 15/12/2026 : À faire → **En cours**.

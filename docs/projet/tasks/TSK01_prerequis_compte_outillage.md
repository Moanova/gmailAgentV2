# TSK01 — Pré-requis compte et outillage (fiche)

Passage en **En cours** le 30/11/2026 (séance 7–8). Aucun dépendance (tâche racine de la phase 1).

## Objectif

Disposer du compte/plan/rôles et de l'outillage nécessaires au scaffolding et au déploiement de
l'app Mistral Studio. **Environnement de développement retenu : Vibe Code Web** (bac à sable
agent) — le poste utilisateur n'a besoin que d'un navigateur.

## Sous-tâches

- [x] Compte/plan/rôles — confirmé par l'utilisateur le 30/11/2026 : compte **pro personnel**
  (Apps, agents managés, Secrets Manager OK), 1 organisation + 1 workspace par défaut, rôles
  **admin + développeur** sur le workspace. → B1 et B2 levés dans `BLOCKERS.md`.
- [x] Clé API de **compte de service** créée et stockée dans le **Secrets Manager** (expiration
  différée : nouvelle clé + rotation une fois le projet opérationnel ; valeur jamais copiée hors
  Secrets Manager).
- [x] Outillage dans le bac à sable Vibe Code Web : Mistral CLI v0.18.1, bun 1.4.0, git 2.47.3,
  uv 0.11.16, Docker 26.1.5 présents ; accès Studio direct via les outils MCP `mistral_mcp_*`.
  CLI du bac à sable non connecté en SSO (`mistral login` = navigateur) → déploiement **par clé
  API** (voie « Deploy with an API key »).
- [x] Guide d'installation Windows 11 (poste optionnel, pour revue/lecture du code en local) :
  `installation/guide-installation-windows11.md` livré le 30/11/2026 (uv, git, CLI+bun
  optionnels, Docker Desktop optionnel pour `mistral dev` uniquement, secrets, dépannage).
- [ ] `mistral deploy` effectif depuis le bac à sable (par clé API) — à valider au premier
  déploiement (TSK03).

## Journal

- 30/11/2026 (s5) : réponses actées — CLI ≠ Vibe ; Docker local-only pour `mistral dev` ;
  `mistral login` = SSO navigateur ; déploiement = commit poussé sur GitHub buildé sur Mistral
  Cloud ; compte pro confirmé, clé service account dans Secrets Manager.
- 30/11/2026 (s6) : Docker non obligatoire ; options A (commit+deploy) / B (Docker Desktop
  Windows 11 : WSL2, virtualisation BIOS, ~4 Go RAM, gratuit perso).
- 30/11/2026 (s7) : périmètre acté — développement dans Vibe Code Web ; poste utilisateur =
  navigateur uniquement (console.mistral.ai = « Mistral Studio », GitHub, consentement connecteur
  Gmail). Kanban TSK01/TSK06 précisés.
- 30/11/2026 (s8) : sous-tâche guide Windows 11 livrée (`installation/guide-installation-windows11.md`) ;
  fiche créée, TSK01 passée en En cours.

## Historique

- 30/11/2026 : À faire → **En cours**.
- 10/12/2026 : **En cours → Terminé** (séance d'appropriation installation poste Windows 11 :
  pré-requis compte/rôles, clé service account, outillage bac à sable et guide d'installation
  satisfaits ; le premier `mistral deploy` par clé API reste à valider en TSK03).

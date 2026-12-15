# Guide d'installation de l'environnement de travail — Windows 11 (gmailAgentV2)

> **Périmètre** : le développement de gmailAgentV2 est réalisé **dans Vibe Code Web** (bac à
> sable agent déjà outillé : Mistral CLI, bun, git, uv, Docker). Ce guide est **optionnel** : il
> ne sert que si vous souhaitez un jour lire, tester ou modifier le code **localement sur votre
> poste Windows 11**. Rien de tout cela n'est requis pour que le projet fonctionne : l'application
> v2 tourne sur Mistral Cloud, et votre poste n'a besoin que d'un **navigateur** (Mistral Studio =
> [console.mistral.ai](https://console.mistral.ai), GitHub, et plus tard le consentement du
> connecteur Gmail dans Studio).
>
> Les commandes PowerShell ci-dessous sont données pour un poste standard avec droits
> administrateur. Docs Mistral consultées le 30/11/2026.

## 1. Pré-requis

| Outil | Obligatoire ? | Installation Windows 11 |
| --- | --- | --- |
| Navigateur (Edge/Chrome/Firefox) | **Oui** (usage normal) | déjà présent — pour [console.mistral.ai](https://console.mistral.ai) et GitHub |
| Git | Oui pour cloner le dépôt | [git-scm.com/download/win](https://git-scm.com/download/win) (installer « Git from the command line » dans le PATH) |
| uv (gestionnaire Python/env) | Oui pour l'outillage du dépôt | PowerShell : `powershell -c "irm https://astral.sh/uv/install.ps1 \| iex"` |
| Python 3.14 | Non (uv le fournit) | `uv venv` télécharge automatiquement l'interpréteur épinglé dans `.python-version` (3.14) |
| Mistral CLI + bun | **Optionnel** (scaffolding/dev/déploiement en local) | **Pas de version Windows native** (doc officielle : macOS/Linux uniquement) — installer dans **WSL2** (voir §6) : `curl -fsSL https://mistral.ai/cli/install.sh \| bash` ; pré-requis git + bun dans WSL, laisser l'installeur installer bun (`MISTRAL_INSTALL_BUN=1`) |
| Docker Desktop | **Optionnel** (uniquement pour `mistral dev` avec Postgres locale) | voir §5 |

## 2. Cloner le dépôt

```powershell
git clone https://github.com/Moanova/gmailAgentV2.git
cd gmailAgentV2
git checkout dev
```

## 3. Environnement Python du dépôt (uv)

Depuis la racine du dépôt :

```powershell
uv venv                        # crée .venv avec l'interpréteur épinglé (.python-version = 3.14)
uv sync --no-install-project   # installe les dépendances verrouillées dans uv.lock
uv sync --locked               # vérification (échoue si uv.lock est périmé)
```

Règle du dépôt : après toute modification de `pyproject.toml`, lancer `uv lock` et **commiter
`uv.lock` dans le même commit** (la CI échoue sinon, `uv sync --locked`). Ne jamais éditer
`uv.lock` à la main ni recréer de `requirements*.txt`.

Vérification : `.venv\Scripts\python.exe --version` → 3.14.x. Sous Windows, les exécutables du
venv sont dans `.venv\Scripts\` (pas `.venv/bin/`).

## 4. Tests et qualité (outillage du dépôt)

```powershell
uv run --all-packages --locked python -m compileall -q apps packages tests
uv run --all-packages --locked python -m pyflakes apps/api/src apps/worker/src
uv run --all-packages --locked python -m pytest tests apps/api/tests apps/worker/tests -q
```

## 5. (Optionnel) Mistral CLI local — scaffolding, dev, deploy

> Le développement effectif se fait dans Vibe Code Web ; cette section ne sert que pour un usage
> local ponctuel. Le CLI du bac à sable se déploie **par clé API** ; en local, `mistral login`
> ouvre le navigateur en SSO avec le même compte que la console.
>
> Sous Windows 11, le CLI n'existe pas en natif (macOS/Linux uniquement) : toutes les commandes
> `mistral ...` de cette section s'exécutent **dans le shell WSL2** (WSL2 installé selon §6).

```bash
# installer le CLI (voir §1, dans WSL2), puis :
mistral login                  # SSO navigateur, même compte que console.mistral.ai
mistral context show           # affiche l'organisation et le workspace actifs (défaut OK si un seul)
mistral --version
```

Déploiement **par clé API** (sans login navigateur) : définir `MISTRAL_API_KEY` en variable
d'environnement de la session PowerShell (`$env:MISTRAL_API_KEY = "..."`) — **jamais dans le
dépôt** (`.env` est ignoré par git) ; voir « Deploy with an API key » dans
[docs.mistral.ai/studio/apps/deploy](https://docs.mistral.ai/studio/apps/deploy).

`mistral deploy` déploie **le commit poussé sur GitHub** (branche `dev`) : les Dockerfiles des
modules sont buildés sur Mistral Cloud — **pas besoin de Docker local pour déployer**.

## 6. (Optionnel) `mistral dev` avec Postgres locale — Docker Desktop

Docker ne sert **qu'à `mistral dev` en local** (Postgres en conteneur). Sans Docker, `mistral dev`
démarre sans base de données (alternative : `DATABASE_URL` vers une Postgres externe).

Sur un PC standard sous Windows 11, c'est possible :

1. PowerShell **administrateur** : `wsl --install` (WSL2 ; redémarrer si demandé) ;
2. Activer la virtualisation matérielle dans le BIOS/UEFI si ce n'est pas déjà le cas (standard
   sur les PC récents) ;
3. Installer **Docker Desktop** ([docker.com/products/desktop](https://www.docker.com/products/desktop/),
   gratuit pour un usage personnel), backend **WSL2** (WSL ≥ 2.1.5 recommandé), ~4 Go de RAM
   alloués ;
4. Vérifier : `docker --version` et `docker info` ; les conteneurs lancés par `mistral dev` sont
   nommés `mistral-dev-*` (`docker ps`).

## 7. Secrets et règles de sécurité

- Aucune clé API ni aucun secret dans le dépôt : `.env` est ignoré par git ; les secrets vont dans
  le **Secrets Manager** du workspace (valeurs write-only) et dans l'onglet **Secrets de l'app par
  module** dans Studio.
- **Pas de `installation/init_oauth.py` en v2** (contrairement à la v1) : plus de token Google en
  local — le consentement Gmail se fait via le **connecteur Gmail built-in** enregistré dans
  Studio (phase 4 du projet), dans le navigateur.

## 8. Checklist de vérification

- [ ] `git --version`, clone OK sur la branche `dev`
- [ ] `uv --version`, `uv venv` + `uv sync --no-install-project` OK, `.venv\Scripts\python.exe --version` = 3.14.x
- [ ] `pytest tests/ -q` passe (une fois `tests/` créé)
- [ ] (optionnel, dans WSL2) `mistral --version`, `mistral login` OK, `mistral context show` affiche la bonne org/workspace
- [ ] (optionnel) `docker info` OK si `mistral dev` souhaité

## 9. Dépannage

- `uv`/`mistral`/`bun` non reconnus après installation → ouvrir un **nouveau** terminal (le PATH
  n'est pris en compte que dans les nouvelles fenêtres) ;
- `mistral` introuvable sous Windows natif → normal : le CLI est macOS/Linux uniquement, l'utiliser
  dans WSL2 (§6) ;
- `wsl --install` échoue → vérifier que la virtualisation est activée dans le BIOS/UEFI et que
  Windows 11 est à jour ;
- `docker info` échoue → Docker Desktop pas démarré, ou backend WSL2 non sélectionné dans les
  réglages de Docker Desktop ;
- la CI échoue sur `uv sync --locked` → `uv.lock` périmé : régénérer avec `uv lock` et commiter.

## 10. Références

- [Mistral Studio — console](https://console.mistral.ai) ; portail admin org : admin.mistral.ai
- [Apps — deploy](https://docs.mistral.ai/studio/apps/deploy) (déploiement par commit, clé API,
  onglet Secrets par module, `mistral apps logs`)
- [Mistral CLI](https://docs.mistral.ai/studio/mistral-cli/overview) (pré-requis bun + git)
- [Develop locally](https://docs.mistral.ai/studio/apps/local-development) (Docker = Postgres
  locale ; `DATABASE_URL` sinon)
- [uv](https://docs.astral.sh/uv/), [Docker Desktop WSL2](https://docs.docker.com/desktop/features/wsl/best-practices/)
- Guide v1 : `installation/guide-installation-windows11.md` du dépôt `gmailAgent` (référence de
  structure ; la partie OAuth Google locale n'existe plus en v2)

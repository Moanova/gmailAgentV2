# Contrat canonique — validation programmatique des synthèses (C1–C6)

Définition **canonique et numérotée** des contrôles C1–C6 pour la v2, référencée par
[`docs/design/conception.md`](../design/conception.md) §6 et
[`docs/design/decisions.md`](../design/decisions.md). Cette définition est autonome : elle ne
renvoie plus au dépôt v1 (reprise de `docs/architecture/validation.md` du dépôt `gmailAgent`, avec
l'adaptation « lecture API réelle via le connecteur Gmail Studio » à la place du client local).

Tout rejet lève une erreur avec un motif explicite (une ligne, sans contenu utilisateur) ; le
refus est renvoyé au modèle et décompté dans les tentatives de synthèse avant abandon propre du
run.

## Contrôles (ordre d'application)

| # | Contrôle | Règle | Implémentation |
| --- | --- | --- | --- |
| C1 | Non-contradiction statut/messages | `echec_technique` → `messages`/`count` nul ET `erreur` renseignée ; `synthese`/`deplaces` → `erreur` vide | validation statut/messages |
| C2 | Non-contradiction statut/erreur | `aucun_message` → `messages` vide ET `erreur` vide | validation statut/erreur |
| C3 | Complétude | statuts avec messages → `messages` non vide | validation complétude |
| C4 | Authenticité des IDs | chaque `message.id` ∈ ids réellement manipulés par les outils (arguments **et** résultats) | collecte des ids réels + validation |
| C5 | Cohérence des compteurs | `count == len(ids)` quand applicable | validation complétude |
| C6 | Cohérence classification (clés de dédoublonnage) | chaque message classé a `message_id_rfc` (normalisé NFC, sans espaces ni `<>`, minuscules) et `empreinte` (SHA-256, 64 hex) conformes, **recalculés depuis la lecture API réelle** (`get_message` via le connecteur Gmail) par l'orchestrateur — rejet si écart, avant toute écriture | validation de format + recalcul C6 côté orchestrateur |

## Gardes de complétude de la conversation (complémentaires de C1–C6)

Threads retournés par `search_threads` tous lus via `get_thread` ; messages lus tous classés ;
écart éventuel entre écritures réellement appliquées et ids déclarés journalisé.

## Normalisation Unicode (appliquée avant toute comparaison, requête ou empreinte)

- **NFC** (`unicodedata.normalize("NFC", ...)`) sur tous les libellés et tous les champs
  normalisés (voir [decisions.md](../design/decisions.md) §Normalisation des libellés) — couvre
  l'alphabet latin étendu, dont les accents français ;
- `Message-ID` : NFC + suppression des espaces et des `<>` + minuscules ;
- empreinte SHA-256 calculée sur le triplet (expéditeur, sujet, corps) normalisé NFC.

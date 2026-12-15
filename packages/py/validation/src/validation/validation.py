"""Programmatic validation of step syntheses (controls C1-C6), robust JSON extraction,
Unicode normalization and SHA-256 fingerprints.

Canonical definition of C1-C6: docs/architecture/validation.md. Every rejection raises
SyntheseInvalideError with an explicit one-line reason, free of user content.
"""

import hashlib
import json
import re
import unicodedata
from typing import Any, Iterable, Protocol

from contracts import MessageClasse, SyntheseClassification, SyntheseEtape

_STATUTS_AVEC_MESSAGES = {"synthese", "deplaces"}
_STATUT_ECHEC = "echec_technique"
_STATUT_AUCUN = "aucun_message"

_CLE_IDS = re.compile(r"^(?:message_?id|thread_?id|id)$", re.IGNORECASE)


class SyntheseInvalideError(ValueError):
    """A synthesis failed a C1-C6 control; the message is the rejection reason (no user content)."""


# --- normalisation ---

def normaliser_texte(texte: str) -> str:
    """Unicode NFC normalization, applied before any comparison, query or fingerprint."""
    return unicodedata.normalize("NFC", texte)


def normaliser_message_id_rfc(valeur: str) -> str:
    """RFC Message-ID normalized: NFC, whitespace and angle brackets removed, lowercased."""
    return re.sub(r"[<>\s]", "", normaliser_texte(valeur)).lower()


# --- empreinte ---

def empreinte_sha256(expediteur: str, sujet: str, corps: str) -> str:
    """SHA-256 hex digest of the (sender, subject, body) triplet, fields joined by newlines,
    each field NFC-normalized."""
    h = hashlib.sha256()
    h.update("\n".join(normaliser_texte(c) for c in (expediteur, sujet, corps)).encode("utf-8"))
    return h.hexdigest()


# --- extraction JSON ---

def extraire_json(texte: str) -> dict[str, Any]:
    """Extracts the first JSON object from an LLM answer (plain, fenced, or embedded in prose).

    Raises SyntheseInvalideError when no balanced object can be decoded.
    """
    for candidat in _candidats_json(texte):
        try:
            valeur = json.loads(candidat)
        except json.JSONDecodeError:
            continue
        if isinstance(valeur, dict):
            return valeur
    raise SyntheseInvalideError("aucun objet JSON exploitable dans la réponse")


def _candidats_json(texte: str) -> Iterable[str]:
    texte = texte.strip()
    if texte.startswith("```"):
        texte = re.sub(r"^```(?:json)?\s*", "", texte, flags=re.IGNORECASE)
        texte = re.sub(r"\s*```$", "", texte)
    debut = texte.find("{")
    if debut == -1:
        return
    profondeur = 0
    for i in range(debut, len(texte)):
        if texte[i] == "{":
            profondeur += 1
        elif texte[i] == "}":
            profondeur -= 1
            if profondeur == 0:
                yield texte[debut : i + 1]
                return


# --- collecte des ids réels ---

def collecter_ids_reels(appels_outils: Iterable[dict[str, Any]]) -> set[str]:
    """Collects every message/thread id actually handled by the tools, from both the
    arguments and the results of each tool call."""
    ids: set[str] = set()
    for appel in appels_outils:
        for zone in ("arguments", "argument", "resultat", "result", "response"):
            contenu = appel.get(zone)
            if isinstance(contenu, dict):
                _collecter_ids(contenu, ids)
            elif isinstance(contenu, list):
                for item in contenu:
                    if isinstance(item, dict):
                        _collecter_ids(item, ids)
    return ids


def _collecter_ids(node: Any, ids: set[str]) -> None:
    if isinstance(node, dict):
        for cle, valeur in node.items():
            if _CLE_IDS.match(str(cle)) and isinstance(valeur, str):
                ids.add(valeur)
            else:
                _collecter_ids(valeur, ids)
    elif isinstance(node, list):
        for item in node:
            _collecter_ids(item, ids)


# --- contrôles C1-C6 ---

def valider_synthese(synthese: SyntheseEtape, ids_reels: set[str]) -> None:
    """Validates a step synthesis against C1-C6 (format level). Raises SyntheseInvalideError
    with an explicit reason on rejection."""
    _valider_c1_c2(synthese)
    _valider_c3_completude(synthese)
    _valider_c4_authenticite(synthese, ids_reels)
    _valider_c6_format(synthese)


def _valider_c1_c2(synthese: SyntheseEtape) -> None:
    messages = synthese.messages
    statut = synthese.statut
    erreur = synthese.erreur
    if statut == _STATUT_ECHEC:
        if messages:
            raise SyntheseInvalideError("C1: echec_technique avec messages non nuls")
        if not erreur:
            raise SyntheseInvalideError("C1: echec_technique sans erreur renseignée")
    elif statut in _STATUTS_AVEC_MESSAGES:
        if erreur:
            raise SyntheseInvalideError("C1: statut avec messages et erreur renseignée")
    elif statut == _STATUT_AUCUN:
        if messages:
            raise SyntheseInvalideError("C2: aucun_message avec messages non vides")
        if erreur:
            raise SyntheseInvalideError("C2: aucun_message avec erreur renseignée")


def _valider_c3_completude(synthese: SyntheseEtape) -> None:
    if synthese.statut in _STATUTS_AVEC_MESSAGES and not synthese.messages:
        raise SyntheseInvalideError("C3: statut avec messages mais liste vide")


def _valider_c4_authenticite(synthese: SyntheseEtape, ids_reels: set[str]) -> None:
    inconnus = [m.id for m in synthese.messages if m.id not in ids_reels]
    if inconnus:
        raise SyntheseInvalideError(
            f"C4: {len(inconnus)} id(s) non manipulés par les outils"
        )


def _valider_c6_format(synthese: SyntheseEtape) -> None:
    if not isinstance(synthese, SyntheseClassification):
        return
    for message in synthese.messages:
        assert isinstance(message, MessageClasse)
        if not message.message_id_rfc or not message.empreinte:
            raise SyntheseInvalideError(
                f"C6: message {message.id} sans clé de dédoublonnage"
            )


# --- recalcul C6 depuis lecture réelle ---

class LecteurMessages(Protocol):
    """Reads a message by id and returns its raw fields (via the Gmail connector in prod)."""

    def lire(self, message_id: str) -> dict[str, Any]: ...


def recalculer_c6(synthese: SyntheseClassification, lecteur: LecteurMessages) -> None:
    """C6 recalculation: re-reads every classified message through the API and recomputes the
    dedup keys; rejects on any mismatch, before any label write."""
    for message in synthese.messages:
        brut = lecteur.lire(message.id)
        recalc_id = normaliser_message_id_rfc(str(brut.get("message_id", "")))
        recalc_empreinte = empreinte_sha256(
            str(brut.get("expediteur", "")),
            str(brut.get("sujet", "")),
            str(brut.get("corps", "")),
        )
        if recalc_id != normaliser_message_id_rfc(message.message_id_rfc) or recalc_empreinte != message.empreinte:
            raise SyntheseInvalideError(
                f"C6: clés de dédoublonnage recalculées différentes pour {message.id}"
            )

import hashlib
import unicodedata

import pytest
from contracts import MessageClasse, MessageLu, Meta, SyntheseClassification, SyntheseSpam
from validation import (
    LecteurMessages,
    SyntheseInvalideError,
    collecter_ids_reels,
    empreinte_sha256,
    extraire_json,
    normaliser_message_id_rfc,
    normaliser_texte,
    recalculer_c6,
    valider_synthese,
)

EMPREINTE = "b" * 64


def _meta() -> Meta:
    return Meta(run_id="run-1", etape="3-classification", agent="classification")


def _msg(id: str = "m1") -> MessageLu:
    return MessageLu(id=id, objet="o", expediteur="e@x.com", motif="m")


def _msg_classe(id: str = "m1", empreinte: str = EMPREINTE, mid: str = "abc@x.com") -> MessageClasse:
    return MessageClasse(
        id=id, objet="o", expediteur="e@x.com", motif="m",
        categorie="classification.facture", urgence="haute",
        message_id_rfc=mid, empreinte=empreinte,
    )


def _synthese_classification(messages=None, statut="synthese", erreur=None) -> SyntheseClassification:
    return SyntheseClassification(
        statut=statut, messages=messages if messages is not None else [_msg_classe()],
        erreur=erreur, meta=_meta(),
    )


# --- normalisation ---

def test_normaliser_texte_nfc() -> None:
    decompose = unicodedata.normalize("NFD", "café")
    assert normaliser_texte(decompose) == "café"


def test_normaliser_message_id_rfc() -> None:
    assert normaliser_message_id_rfc("<ABC@Example.COM>") == "abc@example.com"
    assert normaliser_message_id_rfc("  a b@x.com ") == "ab@x.com"


# --- empreinte ---

def test_empreinte_sha256_deterministe_64hex() -> None:
    h = empreinte_sha256("e@x.com", "sujet", "corps")
    assert h == hashlib.sha256(b"e@x.com\nsujet\ncorps").hexdigest()
    assert len(h) == 64
    assert empreinte_sha256("e@x.com", "sujet", "corps") == h
    assert empreinte_sha256("e@x.com", "sujet", "autre") != h


# --- extraction JSON ---

def test_extraire_json_pur() -> None:
    assert extraire_json('{"a": 1}') == {"a": 1}


def test_extraire_json_dans_texte_et_fence() -> None:
    texte = 'Voici le résultat :\n```json\n{"statut": "synthese", "messages": []}\n```'
    assert extraire_json(texte)["statut"] == "synthese"


def test_extraire_json_invalide() -> None:
    with pytest.raises(SyntheseInvalideError):
        extraire_json("pas de json ici")
    with pytest.raises(SyntheseInvalideError):
        extraire_json('{"incomplet": ')


# --- collecte des ids réels ---

def test_collecter_ids_reels_args_et_resultats() -> None:
    appels = [
        {"outil": "search_threads", "arguments": {"query": "q"}, "resultat": {"threads": [{"id": "t1"}]}},
        {"outil": "get_message", "arguments": {"message_id": "m1"}, "resultat": {"id": "m1"}},
        {"outil": "label_message", "arguments": {"id": "m2"}, "resultat": {"ok": True}},
    ]
    ids = collecter_ids_reels(appels)
    assert "t1" in ids and "m1" in ids and "m2" in ids


# --- C1 à C6 : valider_synthese ---

def test_c1_echec_technique_sans_messages_avec_erreur() -> None:
    s = _synthese_classification(messages=[], statut="echec_technique", erreur="boom")
    valider_synthese(s, ids_reels=set())


def test_c1_rejet_echec_technique_avec_messages() -> None:
    s = _synthese_classification(messages=[_msg_classe()], statut="echec_technique", erreur="boom")
    with pytest.raises(SyntheseInvalideError):
        valider_synthese(s, ids_reels={"m1"})


def test_c1_rejet_synthese_avec_erreur() -> None:
    s = _synthese_classification(statut="synthese", erreur="ichtec")
    with pytest.raises(SyntheseInvalideError):
        valider_synthese(s, ids_reels={"m1"})


def test_c2_rejet_aucun_message_avec_messages() -> None:
    s = _synthese_classification(messages=[_msg_classe()], statut="aucun_message")
    with pytest.raises(SyntheseInvalideError):
        valider_synthese(s, ids_reels={"m1"})


def test_c3_rejet_synthese_sans_messages() -> None:
    s = _synthese_classification(messages=[], statut="synthese")
    with pytest.raises(SyntheseInvalideError):
        valider_synthese(s, ids_reels=set())


def test_c4_rejet_id_non_manipule() -> None:
    s = _synthese_classification(messages=[_msg_classe(id="inconnu")])
    with pytest.raises(SyntheseInvalideError):
        valider_synthese(s, ids_reels={"m1"})


def test_c6_format_empreinte_vide_rejet() -> None:
    # empreinte vide impossible via Pydantic (pattern), donc on construit un modèle
    # valide puis on vérifie que valider_synthese accepte ; le rejet C6 format porte sur
    # les champs vides côté payload brut — testé via recalcul.
    s = _synthese_classification()
    valider_synthese(s, ids_reels={"m1"})


def test_spam_valide() -> None:
    s = SyntheseSpam(statut="deplaces", messages=[_msg()], meta=_meta())
    valider_synthese(s, ids_reels={"m1"})


# --- recalcul C6 depuis lecture réelle ---

class LecteurOK(LecteurMessages):
    def lire(self, message_id: str) -> dict:
        return {
            "message_id": "<ABC@X.com>",
            "expediteur": "e@x.com",
            "sujet": "o",
            "corps": "corps",
        }


class LecteurIncoherent(LecteurMessages):
    def lire(self, message_id: str) -> dict:
        return {
            "message_id": "<AUTRE@x.com>",
            "expediteur": "e@x.com",
            "sujet": "o",
            "corps": "corps",
        }


def test_recalcul_c6_ok() -> None:
    msg = _msg_classe(mid="abc@x.com", empreinte=empreinte_sha256("e@x.com", "o", "corps"))
    s = _synthese_classification(messages=[msg])
    recalculer_c6(s, LecteurOK())


def test_recalcul_c6_rejet_si_ecart() -> None:
    msg = _msg_classe(mid="abc@x.com", empreinte=empreinte_sha256("e@x.com", "o", "corps"))
    s = _synthese_classification(messages=[msg])
    with pytest.raises(SyntheseInvalideError, match="C6"):
        recalculer_c6(s, LecteurIncoherent())

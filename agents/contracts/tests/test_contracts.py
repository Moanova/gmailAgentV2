import json
from datetime import UTC

import pytest
from pydantic import TypeAdapter, ValidationError

from contracts import (
    MessageClasse,
    MessageLu,
    Meta,
    RapportFinal,
    ResumeRun,
    SyntheseClassification,
    SyntheseEtape,
    SyntheseSpam,
)

EMPREINTE = "a" * 64
MESSAGE_ID_RFC = "abc123@example.com"


def _meta() -> Meta:
    return Meta(run_id="run-001", etape="1-spam", agent="spam")


def _message_lu() -> MessageLu:
    return MessageLu(id="m1", objet="Sujet", expediteur="a@b.c", motif="pub")


def _message_classe() -> MessageClasse:
    return MessageClasse(
        id="m1",
        objet="Sujet",
        expediteur="a@b.c",
        motif="facture",
        categorie="finance.facture",
        urgence="haute",
        message_id_rfc=MESSAGE_ID_RFC,
        empreinte=EMPREINTE,
    )


def test_meta_defaults_timestamp_utc() -> None:
    meta = _meta()
    assert meta.timestamp.tzinfo is UTC
    assert meta.run_id == "run-001"


def test_meta_forbids_extra_fields() -> None:
    with pytest.raises(ValidationError):
        Meta(run_id="r", etape="e", agent="a", extra_field=1)


def _classe(**overrides) -> MessageClasse:
    base = dict(
        id="m1", objet="o", expediteur="e", motif="m",
        categorie="finance.facture", urgence="haute",
        message_id_rfc=MESSAGE_ID_RFC, empreinte=EMPREINTE,
    )
    base.update(overrides)
    return MessageClasse(**base)


def test_message_classe_patterns() -> None:
    with pytest.raises(ValidationError):
        _classe(empreinte="XYZ")
    with pytest.raises(ValidationError):
        _classe(message_id_rfc="avec espaces@example.com")
    with pytest.raises(ValidationError):
        _classe(categorie="Pas Une Cle")


def test_synthese_spam_json_round_trip() -> None:
    syn = SyntheseSpam(statut="deplaces", messages=[_message_lu()], meta=_meta())
    data = syn.model_dump(mode="json")
    json.dumps(data)
    restauree = SyntheseSpam.model_validate_json(json.dumps(data))
    assert restauree == syn
    assert data["agent"] == "spam"


def test_synthese_classification_json_round_trip() -> None:
    syn = SyntheseClassification(
        statut="synthese", messages=[_message_classe()], meta=_meta()
    )
    data = syn.model_dump(mode="json")
    restauree = SyntheseClassification.model_validate_json(json.dumps(data))
    assert restauree == syn
    assert data["messages"][0]["empreinte"] == EMPREINTE


def test_synthese_etape_discriminator() -> None:
    spam = SyntheseSpam(statut="aucun_message", messages=[], meta=_meta())
    classe = SyntheseClassification(statut="synthese", messages=[_message_classe()], meta=_meta())
    adapter = TypeAdapter(SyntheseEtape)
    for obj in (spam, classe):
        data = obj.model_dump(mode="json")
        restaure = adapter.validate_python(data)
        assert restaure.agent == obj.agent


def test_resume_run_validators() -> None:
    r = ResumeRun(par_categorie={"finance.facture": 2}, par_urgence={"haute": 1}, spam_deplaces=3)
    assert r.doublons == 0
    with pytest.raises(ValidationError):
        ResumeRun(par_categorie={"invalide": 1})
    with pytest.raises(ValidationError):
        ResumeRun(par_urgence={"critique": 1})
    with pytest.raises(ValidationError):
        ResumeRun(spam_deplaces=-1)


def test_rapport_final_json_round_trip() -> None:
    rapport = RapportFinal(
        meta=_meta(),
        synthese_spam=SyntheseSpam(statut="deplaces", messages=[_message_lu()], meta=_meta()),
        synthese_classification=SyntheseClassification(
            statut="synthese", messages=[_message_classe()], meta=_meta()
        ),
        resume=ResumeRun(par_categorie={"finance.facture": 1}),
        statut_global="succes",
    )
    data = rapport.model_dump(mode="json")
    json.dumps(data)
    restaure = RapportFinal.model_validate_json(json.dumps(data))
    assert restaure == rapport
    assert restaure.statut_global == "succes"

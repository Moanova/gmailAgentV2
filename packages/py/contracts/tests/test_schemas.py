import pytest

from contracts import AGENT_CLASSIFICATION, AGENT_SPAM
from contracts.schemas import AgentInconnuError, schema_agent_strict

REGISTRE = [
    "classification.facture",
    "classification.newsletter",
    "classification.notification",
    "spam.confirme",
]


def _payload(schema: dict) -> dict:
    assert schema["type"] == "json_schema"
    js = schema["json_schema"]
    assert js["strict"] is True
    return js["schema"]


def test_schema_spam_strict_structure() -> None:
    schema = schema_agent_strict(AGENT_SPAM, REGISTRE)
    payload = _payload(schema)
    assert payload["additionalProperties"] is False
    props = payload["properties"]
    assert props["statut"]["enum"] == ["deplaces", "aucun_message", "echec_technique"]
    assert "meta" not in props and "agent" not in props
    assert "meta" not in payload["required"] and "agent" not in payload["required"]
    assert set(payload["required"]) == {"statut", "messages"}


def test_schema_classification_enums_from_registre() -> None:
    schema = schema_agent_strict(AGENT_CLASSIFICATION, REGISTRE)
    payload = _payload(schema)
    props = payload["properties"]
    assert props["statut"]["enum"] == ["synthese", "aucun_message", "echec_technique"]
    message = payload["$defs"]["MessageClasse"]["properties"]
    assert message["categorie"]["enum"] == [
        "classification.facture",
        "classification.newsletter",
        "classification.notification",
    ]
    assert message["urgence"]["enum"] == ["haute", "moyenne", "basse"]


def test_enums_follow_registry_changes() -> None:
    autre = ["classification.rapport", "spam.confirme"]
    s1 = _payload(schema_agent_strict(AGENT_CLASSIFICATION, REGISTRE))
    s2 = _payload(schema_agent_strict(AGENT_CLASSIFICATION, autre))
    c1 = s1["$defs"]["MessageClasse"]["properties"]["categorie"]["enum"]
    c2 = s2["$defs"]["MessageClasse"]["properties"]["categorie"]["enum"]
    assert c1 != c2
    assert c2 == ["classification.rapport"]


def test_no_physical_label_name_in_schema() -> None:
    schema = schema_agent_strict(AGENT_CLASSIFICATION, REGISTRE)
    import json

    dump = json.dumps(schema)
    for physique in ("Agent/traité", "INBOX", "SPAM"):
        assert physique not in dump


def test_unknown_agent_raises() -> None:
    with pytest.raises(AgentInconnuError):
        schema_agent_strict("suppression", REGISTRE)


def test_unused_defs_are_dropped() -> None:
    schema = _payload(schema_agent_strict(AGENT_SPAM, REGISTRE))
    defs = schema.get("$defs", {})
    assert "Meta" not in defs

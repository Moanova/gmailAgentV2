"""TSK16: managed agent definitions — versioned prompts, strict structured output with
dynamic enums from the label registry, allow-listed tools."""

from pathlib import Path

from agents_def import definir_agents, lister_agents

CONFIG = Path(__file__).resolve().parents[4] / "config"
ALLOW_LIST = {"search_threads", "get_thread", "get_message", "label_message", "list_labels"}


def test_deux_agents_spam_et_classification() -> None:
    agents = lister_agents(CONFIG)
    assert set(agents) == {"spam", "classification"}


def test_prompts_non_vides_et_versionnes() -> None:
    agents = lister_agents(CONFIG)
    for nom, defn in agents.items():
        assert defn.prompt.strip(), f"prompt vide pour {nom}"
        assert defn.prompt_file.endswith(".md")


def test_outils_allow_list() -> None:
    for defn in lister_agents(CONFIG).values():
        assert set(defn.tools) == ALLOW_LIST


def test_schema_strict_avec_enums_dynamiques() -> None:
    agents = lister_agents(CONFIG)
    for defn in agents.values():
        rf = defn.response_format
        assert rf["type"] == "json_schema"
        assert rf["json_schema"]["strict"] is True
        payload = rf["json_schema"]["schema"]
        assert payload["additionalProperties"] is False
        assert "meta" not in payload["properties"]
    # enums categorie depuis le registre (clés classification.* de config/labels.yaml)
    cls = agents["classification"].response_format["json_schema"]["schema"]
    categorie = cls["$defs"]["MessageClasse"]["properties"]["categorie"]["enum"]
    assert "classification.a-repondre" in categorie
    assert "classification.information" in categorie
    assert all(c.startswith("classification.") for c in categorie)


def test_enums_changent_avec_le_registre(tmp_path: Path) -> None:
    import yaml

    (tmp_path / "labels.yaml").write_text(
        "libelles:\n  classification.rapport:\n    libelle: \"Agent/rapport\"\n",
        encoding="utf-8",
    )
    (tmp_path / "settings.yaml").write_text("settings: {}\n", encoding="utf-8")
    agents = lister_agents(tmp_path)
    cls = agents["classification"].response_format["json_schema"]["schema"]
    assert cls["$defs"]["MessageClasse"]["properties"]["categorie"]["enum"] == ["classification.rapport"]

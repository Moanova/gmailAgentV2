"""The standalone agent project `agents/` embeds a copy of `config/` so that
`mistral agents deploy` can build the `agents/` working directory alone. This test
keeps the two copies identical (TSK30)."""

from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
APP_CONFIG = ROOT / "config"
AGENTS_CONFIG = ROOT / "agents" / "config"


@pytest.mark.parametrize("name", ["labels.yaml", "settings.yaml"])
def test_agents_config_matches_app_config(name: str) -> None:
    assert (AGENTS_CONFIG / name).read_bytes() == (APP_CONFIG / name).read_bytes()

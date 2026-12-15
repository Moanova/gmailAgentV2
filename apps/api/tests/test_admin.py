"""TSK13: admin configuration API — labels/settings CRUD with config_history, label migration,
validation. DB on SQLite in-memory; Gmail connector mocked."""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.pool import StaticPool
from sqlmodel import Session, SQLModel

import db.models  # noqa: F401
from api.admin.service import get_session
from api.main import create_app
from mistralai_capabilities.fastapi.hooks import FastAPIHooks
from utils.mistral import CallerCredentials, install_caller_credentials


@pytest.fixture()
def session() -> Session:
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    SQLModel.metadata.create_all(engine)
    with Session(engine) as s:
        yield s


@pytest.fixture()
def client(session: Session) -> TestClient:
    install_caller_credentials(lambda: CallerCredentials(server_url="http://testserver", token="t"))
    yield_app = create_app(hooks=FastAPIHooks.empty())
    yield_app.dependency_overrides[get_session] = lambda: session
    with TestClient(yield_app) as c:
        yield c
    install_caller_credentials(None)


def test_get_libelles_vide_au_depart(client: TestClient) -> None:
    r = client.get("/api/admin/libelles")
    assert r.status_code == 200
    assert r.json() == {}


def test_put_libelle_cree_et_historise(client: TestClient, session: Session) -> None:
    r = client.put(
        "/api/admin/libelles/classification.facture",
        json={"libelle": "Agent/facture", "description": "Factures"},
    )
    assert r.status_code == 200
    r2 = client.get("/api/admin/libelles")
    assert r2.json()["classification.facture"]["libelle"] == "Agent/facture"
    histo = client.get("/api/admin/config-history").json()
    assert any(h["table"] == "libelles" and h["cle"] == "classification.facture" for h in histo)


def test_put_libelle_invalide_rejete(client: TestClient) -> None:
    r = client.put(
        "/api/admin/libelles/bad key",
        json={"libelle": "Agent/x"},
    )
    assert r.status_code in (400, 422)
    r = client.put(
        "/api/admin/libelles/suivi.x",
        json={"libelle": "PasAgent/x"},
    )
    assert r.status_code in (400, 422)


def test_put_setting_et_historique(client: TestClient) -> None:
    r = client.put("/api/admin/settings/retention_runs_jours", json={"valeur": "30"})
    assert r.status_code == 200
    assert client.get("/api/admin/settings").json()["retention_runs_jours"]["valeur"] == "30"
    histo = client.get("/api/admin/config-history").json()
    assert any(h["table"] == "settings" and h["cle"] == "retention_runs_jours" for h in histo)


def test_migrer_libelle_appelle_update_label(client: TestClient, monkeypatch) -> None:
    client.put(
        "/api/admin/libelles/suivi.traite",
        json={"libelle": "Agent/traité", "description": "traité"},
    )
    appels = []
    monkeypatch.setattr(
        "api.admin.service.update_label_gmail",
        lambda ancien, nouveau: appels.append((ancien, nouveau)) or "L99",
    )
    r = client.post(
        "/api/admin/libelles/suivi.traite/migrer",
        json={"nouveau_libelle": "Agent/traite-v2"},
    )
    assert r.status_code == 200
    assert appels == [("Agent/traité", "Agent/traite-v2")]
    assert client.get("/api/admin/libelles").json()["suivi.traite"]["libelle"] == "Agent/traite-v2"
    histo = client.get("/api/admin/config-history").json()
    assert any(h["table"] == "libelles" and h["nouvelle_valeur"].startswith("Agent/traite-v2") for h in histo)

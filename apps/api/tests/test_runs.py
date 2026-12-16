"""TSK21: runs API — GET /runs, GET /runs/{id}/rapport, POST /runs {mode}, POST /runs/{id}/cancel."""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.pool import StaticPool
from sqlmodel import Session, SQLModel

import db.models  # noqa: F401
from api.main import create_app
from api.runs.service import LanceurWorkflow, get_lanceur, get_session
from db.models.gmailagent import Metrique, Rapport, Run
from mistralai_capabilities.fastapi.hooks import FastAPIHooks
from utils.mistral import CallerCredentials, install_caller_credentials


@pytest.fixture()
def session() -> Session:
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    SQLModel.metadata.create_all(engine)
    with Session(engine) as s:
        yield s


class FauxLanceur:
    def __init__(self) -> None:
        self.lances: list[tuple[str, str]] = []
        self.annules: list[str] = []

    def lancer(self, run_id: str, mode: str) -> None:
        self.lances.append((run_id, mode))

    def annuler(self, run_id: str) -> None:
        self.annules.append(run_id)


@pytest.fixture()
def lanceur() -> FauxLanceur:
    return FauxLanceur()


@pytest.fixture()
def client(session: Session, lanceur: FauxLanceur) -> TestClient:
    install_caller_credentials(lambda: CallerCredentials(server_url="http://t", token="t"))
    app = create_app(hooks=FastAPIHooks.empty())
    app.dependency_overrides[get_session] = lambda: session
    app.dependency_overrides[get_lanceur] = lambda: lanceur
    with TestClient(app) as c:
        yield c
    install_caller_credentials(None)


def test_get_runs_liste(session: Session, client: TestClient) -> None:
    session.add(Run(run_id="r1", mode="dry-run", statut="succes"))
    session.commit()
    r = client.get("/api/runs")
    assert r.status_code == 200
    assert any(x["run_id"] == "r1" for x in r.json())


def test_get_runs_expose_les_metriques_du_run(session: Session, client: TestClient) -> None:
    """TSK26 (D5): per-run metrics are exposed through the runs API."""
    session.add(Run(run_id="r1", mode="dry-run", statut="succes"))
    session.add(Run(run_id="r2", mode="dry-run", statut="en_cours"))
    session.add(Metrique(run_id="r1", duree_s=12.5, tokens_entree=100, tokens_sortie=40, tokens_cache=10))
    session.commit()
    r = client.get("/api/runs")
    assert r.status_code == 200
    entries = {x["run_id"]: x for x in r.json()}
    assert entries["r1"]["metriques"] == {
        "duree_s": 12.5,
        "tokens_entree": 100,
        "tokens_sortie": 40,
        "tokens_cache": 10,
    }
    assert entries["r2"]["metriques"] is None


def test_get_rapport(session: Session, client: TestClient) -> None:
    session.add(Run(run_id="r1", mode="dry-run", statut="succes"))
    session.add(Rapport(run_id="r1", rapport={"statut_global": "succes"}))
    session.commit()
    r = client.get("/api/runs/r1/rapport")
    assert r.status_code == 200
    assert r.json()["rapport"]["statut_global"] == "succes"


def test_post_run_dry_run_par_defaut(session: Session, client: TestClient, lanceur: FauxLanceur) -> None:
    r = client.post("/api/runs", json={})
    assert r.status_code in (200, 201, 202)
    body = r.json()
    assert body["mode"] == "dry-run"
    assert lanceur.lances[0][1] == "dry-run"
    assert session.get(Run, body["run_id"]) is not None


def test_post_run_mode_invalide(client: TestClient) -> None:
    r = client.post("/api/runs", json={"mode": "bidon"})
    assert r.status_code in (400, 422)


def test_post_cancel(session: Session, client: TestClient, lanceur: FauxLanceur) -> None:
    session.add(Run(run_id="r1", mode="dry-run", statut="en_cours"))
    session.commit()
    r = client.post("/api/runs/r1/cancel")
    assert r.status_code == 200
    assert session.get(Run, "r1").statut == "annule"
    assert lanceur.annules == ["r1"]


class _FauxExecutions:
    def __init__(self, sink: list) -> None:
        self._sink = sink

    async def cancel_workflow_execution_async(self, *, execution_id: str, **kwargs) -> None:
        self._sink.append(("cancel", execution_id))


class _FauxWorkflows:
    def __init__(self, sink: list) -> None:
        self._sink = sink
        self.executions = _FauxExecutions(sink)

    async def execute_workflow_async(self, **kwargs) -> None:
        self._sink.append(("execute", kwargs))


class FauxClientWorkflows:
    def __init__(self) -> None:
        self.sink: list = []
        self.workflows = _FauxWorkflows(self.sink)


def _patch_client_workflows(monkeypatch, faux: FauxClientWorkflows) -> None:
    from mistralai_capabilities.workflows import client as wf_client

    async def fake_get_client():
        return faux

    monkeypatch.setattr(wf_client, "get_client", fake_get_client)


def test_lanceur_demarre_run_tri_sur_le_deploiement_worker(monkeypatch) -> None:
    from api.runs.service import LanceurWorkflows

    faux = FauxClientWorkflows()
    _patch_client_workflows(monkeypatch, faux)
    lanceur = LanceurWorkflows("github-moanova-gmailagentv2-worker")
    lanceur.lancer("r1", "dry-run")
    kind, kwargs = faux.sink[0]
    assert kind == "execute"
    assert kwargs["workflow_identifier"] == "run-tri"
    assert kwargs["execution_id"] == "r1"
    assert kwargs["input"] == {"mode": "dry-run", "run_id": "r1"}
    assert kwargs["wait_for_result"] is False
    assert kwargs["deployment_name"] == "github-moanova-gmailagentv2-worker"


def test_lanceur_demarre_avec_le_token_du_caller_quand_dispo(monkeypatch) -> None:
    from api.runs.service import LanceurWorkflows
    from utils.mistral import CallerCredentials, install_caller_credentials

    install_caller_credentials(lambda: CallerCredentials(server_url="http://t", token="tok-user"))
    try:
        faux = FauxClientWorkflows()
        creds: dict = {}

        class FauxMistral:
            def __init__(self, api_key=None, server_url=None, **kw) -> None:
                creds.update(api_key=api_key, server_url=server_url)
                self.workflows = faux.workflows

        monkeypatch.setattr("mistralai.client.Mistral", FauxMistral)
        LanceurWorkflows("w").lancer("r1", "dry-run")
        assert creds == {"api_key": "tok-user", "server_url": "http://t"}
        assert faux.sink and faux.sink[0][0] == "execute"
    finally:
        install_caller_credentials(None)


def test_lanceur_repli_client_app_sans_caller(monkeypatch) -> None:
    from api.runs.service import LanceurWorkflows
    from utils.mistral import install_caller_credentials

    install_caller_credentials(None)
    faux = FauxClientWorkflows()
    _patch_client_workflows(monkeypatch, faux)
    LanceurWorkflows("w").lancer("r1", "dry-run")
    assert faux.sink and faux.sink[0][0] == "execute"


def test_lanceur_annule_l_execution_du_run(monkeypatch) -> None:
    from api.runs.service import LanceurWorkflows

    faux = FauxClientWorkflows()
    _patch_client_workflows(monkeypatch, faux)
    LanceurWorkflows("w").annuler("r1")
    assert faux.sink == [("cancel", "r1")]


def test_get_lanceur_lit_workflows_deployment_name(monkeypatch) -> None:
    import env.workflows as wenv
    from api.runs.service import get_lanceur

    monkeypatch.setattr(
        wenv, "env", wenv.Env(workflows_deployment_name="mon-worker", _env_file=None)
    )
    lanceur = get_lanceur()
    assert lanceur._deployment_name == "mon-worker"

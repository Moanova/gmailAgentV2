"""TSK30: production ServiceAgents — sessions one-shot via the Agents SDK towards the
deployed managed agents (spam, classification), mapping agent name -> agent id from env,
429/5xx translated to ErreurTemporaire (retry handled by AppelsAgents), cancel on finish."""

import httpx
import pytest
from mistralai.agents import APIStatusError

from worker.agents_client import ErreurTemporaire
from worker.service_agents import ServiceAgentsProd, service_agents_prod_depuis_env

IDS = {"spam": "id-spam", "classification": "id-classification"}


class FauxTour:
    def __init__(self, text: str) -> None:
        self.text = text


class FauxSessionSDK:
    """Async fake, like the real SDK (Session.run / Session.cancel are coroutines)."""

    def __init__(self, reponse: str = "", erreur: Exception | None = None) -> None:
        self.reponse = reponse
        self.erreur = erreur
        self.annulee = False
        self.entrees: list[str] = []

    async def run(self, entree: str):
        self.entrees.append(entree)
        if self.erreur is not None:
            raise self.erreur
        return FauxTour(self.reponse)

    async def cancel(self) -> None:
        self.annulee = True


class FauxHandle:
    def __init__(self, session: FauxSessionSDK) -> None:
        self.session = session
        self.sessions_creees = 0

    async def start_session(self) -> FauxSessionSDK:
        self.sessions_creees += 1
        return self.session


def _status_error(code: int) -> APIStatusError:
    return APIStatusError(
        f"HTTP {code}",
        request=httpx.Request("POST", "https://api.mistral.ai/v1/agents/sessions"),
        response=httpx.Response(code),
    )


def _service(session_sdk: FauxSessionSDK, chargeur_enregistre: list | None = None) -> ServiceAgentsProd:
    handle = FauxHandle(session_sdk)

    def chargeur(agent_id: str):
        if chargeur_enregistre is not None:
            chargeur_enregistre.append(agent_id)
        return handle

    return ServiceAgentsProd(IDS, chargeur=chargeur), handle


def test_creer_session_charge_par_id_depuis_env() -> None:
    session_sdk = FauxSessionSDK(reponse="ok")
    charges: list = []
    service, handle = _service(session_sdk, charges)
    session = service.creer_session("spam")
    assert charges == ["id-spam"]
    assert handle.sessions_creees == 1
    assert session.run("entree") == "ok"
    session.cancel()
    assert session_sdk.annulee is True


def test_mapping_classification() -> None:
    session_sdk = FauxSessionSDK(reponse="ok")
    charges: list = []
    service, _ = _service(session_sdk, charges)
    service.creer_session("classification")
    assert charges == ["id-classification"]


def test_agent_inconnu_rejete() -> None:
    service, _ = _service(FauxSessionSDK())
    with pytest.raises(ValueError, match="inconnu"):
        service.creer_session("inconnu")


def test_run_renvoie_le_texte_du_tour() -> None:
    session_sdk = FauxSessionSDK(reponse='{"statut": "ok"}')
    service, _ = _service(session_sdk)
    session = service.creer_session("spam")
    assert session.run("donne moi la synthese") == '{"statut": "ok"}'
    assert session_sdk.entrees == ["donne moi la synthese"]


@pytest.mark.parametrize("code", [429, 500, 503])
def test_429_et_5xx_deviennent_erreur_temporaire(code: int) -> None:
    service, _ = _service(FauxSessionSDK(erreur=_status_error(code)))
    session = service.creer_session("spam")
    with pytest.raises(ErreurTemporaire):
        session.run("x")


def test_4xx_non_retryable_relevee_telle_quelle() -> None:
    service, _ = _service(FauxSessionSDK(erreur=_status_error(400)))
    session = service.creer_session("spam")
    with pytest.raises(APIStatusError):
        session.run("x")


def test_depuis_env_lit_les_ids(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("AGENT_SPAM_ID", "id-spam-env")
    monkeypatch.setenv("AGENT_CLASSIFICATION_ID", "id-class-env")
    charges: list = []
    service = service_agents_prod_depuis_env(chargeur=lambda agent_id: charges.append(agent_id) or FauxHandle(FauxSessionSDK()))
    service.creer_session("spam")
    service.creer_session("classification")
    assert charges == ["id-spam-env", "id-class-env"]


def test_cle_api_lue_depuis_token_sa(monkeypatch: pytest.MonkeyPatch, tmp_path) -> None:
    from worker.service_agents import _cle_api, _charger_agent
    import worker.service_agents as sa

    token = tmp_path / "sa-token"
    token.write_text("tok-123\n")
    monkeypatch.setenv("MISTRAL_SA_TOKEN_PATH", str(token))
    monkeypatch.delenv("MISTRAL_API_KEY", raising=False)
    assert _cle_api() == "tok-123"

    appels: list = []
    monkeypatch.setattr(sa.sdk_agents.Agent, "load_from", lambda **kw: appels.append(kw) or "handle")
    monkeypatch.setattr(sa, "_client_agents_depuis_workflow", lambda: None)
    assert _charger_agent("id-spam") == "handle"
    assert appels == [{"agent_id": "id-spam", "api_key": "tok-123"}]


def test_cle_api_repli_env(monkeypatch: pytest.MonkeyPatch) -> None:
    from worker.service_agents import _cle_api
    monkeypatch.delenv("MISTRAL_SA_TOKEN_PATH", raising=False)
    monkeypatch.setenv("MISTRAL_API_KEY", "env-key")
    assert _cle_api() == "env-key"


def test_chargeur_prefere_client_workflow(monkeypatch: pytest.MonkeyPatch) -> None:
    import worker.service_agents as sa

    appels: list = []
    monkeypatch.setattr(sa.sdk_agents.Agent, "load_from", lambda **kw: appels.append(kw) or "handle")
    monkeypatch.setattr(sa, "_client_agents_depuis_workflow", lambda: "client-obo")
    assert sa._charger_agent("id-spam") == "handle"
    assert appels == [{"agent_id": "id-spam", "client": "client-obo"}]


def test_run_sync_propage_les_contextvars() -> None:
    import contextvars

    from worker.service_agents import _run_sync

    var = contextvars.ContextVar("var", default="defaut")
    var.set("obo-user")

    async def lire():
        return var.get()

    assert _run_sync(lire()) == "obo-user"


def test_chargeur_repli_cle_api_hors_workflow(monkeypatch: pytest.MonkeyPatch, tmp_path) -> None:
    import worker.service_agents as sa

    token = tmp_path / "sa-token"
    token.write_text("tok-xyz")
    monkeypatch.setenv("MISTRAL_SA_TOKEN_PATH", str(token))
    monkeypatch.delenv("MISTRAL_API_KEY", raising=False)
    appels: list = []
    monkeypatch.setattr(sa.sdk_agents.Agent, "load_from", lambda **kw: appels.append(kw) or "handle")
    monkeypatch.setattr(sa, "_client_agents_depuis_workflow", lambda: None)
    assert sa._charger_agent("id-spam") == "handle"
    assert appels == [{"agent_id": "id-spam", "api_key": "tok-xyz"}]

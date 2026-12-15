"""TSK17: agent calls from the worker — one-shot session per run, cancel on finish
(even on error), retry 3x with exponential backoff + jitter on 429/5xx, synthesis
parsed and validated (C1-C6)."""

import pytest

from contracts import Meta
from validation import SyntheseInvalideError
from worker.agents_client import AppelsAgents, ErreurTemporaire, executer_synthese

SYNTHESE_JSON = (
    '{"statut": "deplaces", "messages": [{"id": "m1", "objet": "o", "expediteur": "e@x", "motif": "m"}]}'
)


class FausseSession:
    def __init__(self, reponse: str, echecs: int = 0) -> None:
        self.reponse = reponse
        self.echecs = echecs
        self.annulee = False
        self.nb_runs = 0

    def run(self, entree: str) -> str:
        self.nb_runs += 1
        if self.echecs > 0:
            self.echecs -= 1
            raise ErreurTemporaire("429 rate limited")
        return self.reponse

    def cancel(self) -> None:
        self.annulee = True


class FauxServiceAgents:
    def __init__(self, session: FausseSession) -> None:
        self.session = session
        self.sessions_creees = 0

    def creer_session(self, agent: str) -> FausseSession:
        self.sessions_creees += 1
        return self.session


def _appels(session: FausseSession, sleeps: list | None = None) -> AppelsAgents:
    service = FauxServiceAgents(session)
    return AppelsAgents(service=service, dormir=(lambda s: sleeps.append(s)) if sleeps is not None else None)


def test_session_one_shot_et_cancel_en_fin() -> None:
    session = FausseSession(SYNTHESE_JSON)
    appels = _appels(session)
    meta = Meta(run_id="r1", etape="1-spam", agent="spam")
    synthese = executer_synthese(appels, "spam", meta, "entree", ids_reels={"m1"})
    assert synthese.statut == "deplaces"
    assert session.annulee is True
    assert appels._service.sessions_creees == 1


def test_cancel_aussi_en_cas_erreur() -> None:
    session = FausseSession("pas du json")
    appels = _appels(session)
    meta = Meta(run_id="r1", etape="1-spam", agent="spam")
    with pytest.raises(SyntheseInvalideError):
        executer_synthese(appels, "spam", meta, "entree", ids_reels={"m1"})
    assert session.annulee is True


def test_retry_3x_sur_429_avec_backoff() -> None:
    session = FausseSession(SYNTHESE_JSON, echecs=2)
    sleeps: list = []
    appels = _appels(session, sleeps)
    meta = Meta(run_id="r1", etape="1-spam", agent="spam")
    executer_synthese(appels, "spam", meta, "entree", ids_reels={"m1"})
    assert session.nb_runs == 3
    assert len(sleeps) == 2
    assert sleeps[1] > sleeps[0]  # backoff croissant


def test_retry_epuise_apres_3_tentatives() -> None:
    session = FausseSession(SYNTHESE_JSON, echecs=5)
    appels = _appels(session, [])
    meta = Meta(run_id="r1", etape="1-spam", agent="spam")
    with pytest.raises(ErreurTemporaire):
        executer_synthese(appels, "spam", meta, "entree", ids_reels={"m1"})
    assert session.nb_runs == 3
    assert session.annulee is True


def test_appels_agents_expose_executer_comme_methode() -> None:
    # run_tri appelle deps.appels.executer(...) : la méthode doit exister et déléguer
    # à executer_synthese (session one-shot, cancel en finally, validation C1-C6).
    session = FausseSession(SYNTHESE_JSON)
    appels = _appels(session)
    meta = Meta(run_id="r1", etape="1-spam", agent="spam")
    synthese = appels.executer("spam", meta, "entree", ids_reels={"m1"})
    assert synthese.messages[0].id == "m1"
    assert session.annulee

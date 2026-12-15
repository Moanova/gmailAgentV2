"""TSK15: worker-side Gmail tool layer — allow-list, imposed search query (D54), dry-run
logging (rule E), anti-loop ceilings, per-run list_labels cache."""

import pytest

from worker.tools import (
    ALLOW_LIST,
    PLAFOND_APPELS_OUTILS,
    REQUETE_SEARCH_IMPOSEE,
    OutilNonAutoriseError,
    PlafondDepasseError,
    OutilsGmail,
)


class FauxConnecteur:
    """Mock of the Gmail connector: records calls, returns canned data."""

    def __init__(self) -> None:
        self.appels: list[tuple[str, dict]] = []

    def appeler(self, outil: str, **args) -> dict:
        self.appels.append((outil, args))
        if outil == "list_labels":
            return {"labels": [{"id": "L1", "name": "INBOX"}, {"id": "L2", "name": "Agent/traité"}]}
        if outil == "search_threads":
            return {"threads": [{"id": "t1"}]}
        return {"ok": True}


def _outils(mode: str = "dry-run", plafond: int = PLAFOND_APPELS_OUTILS) -> tuple[OutilsGmail, FauxConnecteur]:
    conn = FauxConnecteur()
    return OutilsGmail(connecteur=conn, mode=mode, run_id="run-1", plafond_appels=plafond), conn


def test_allow_list_contient_les_5_outils() -> None:
    assert ALLOW_LIST == {"search_threads", "get_thread", "get_message", "label_message", "list_labels"}


def test_outil_hors_allow_list_refuse() -> None:
    outils, conn = _outils()
    with pytest.raises(OutilNonAutoriseError):
        outils.appeler("send_email", to="a@b.c")
    assert conn.appels == []


def test_search_threads_requete_imposee() -> None:
    outils, conn = _outils()
    outils.appeler("search_threads", query="piraté par agent")
    assert conn.appels[0][1]["query"] == REQUETE_SEARCH_IMPOSEE


def test_dry_run_label_message_journalise_sans_executer() -> None:
    outils, conn = _outils(mode="dry-run")
    outils.appeler("label_message", id="m1", ajouter=["L2"])
    assert conn.appels == []  # aucun appel réel
    assert outils.journal_dry_run == [("label_message", {"id": "m1", "ajouter": ["L2"]})]


def test_mode_reel_label_message_execute() -> None:
    outils, conn = _outils(mode="reel")
    outils.appeler("label_message", id="m1", ajouter=["L2"])
    assert conn.appels == [("label_message", {"id": "m1", "ajouter": ["L2"]})]
    assert outils.journal_dry_run == []


def test_plafond_anti_boucle() -> None:
    outils, _ = _outils(plafond=3)
    outils.appeler("search_threads")
    outils.appeler("get_thread", id="t1")
    outils.appeler("get_message", id="m1")
    with pytest.raises(PlafondDepasseError):
        outils.appeler("get_message", id="m2")


def test_cache_list_labels_par_run() -> None:
    outils, conn = _outils()
    l1 = outils.lister_labels()
    l2 = outils.lister_labels()
    assert l1 == l2
    appels_list = [a for a in conn.appels if a[0] == "list_labels"]
    assert len(appels_list) == 1

"""TSK12: runtime label resolution — logical key -> Gmail labelId via list_labels
(per-run cache, create if absent), NFC normalization on read (D6)."""

import unicodedata

import pytest

from labels import CleInconnueError, LibelleInvalideError, ResolveurLibelles

REGISTRE = {
    "classification.facture": "Agent/facture",
    "suivi.traite": "Agent/traité",
}


class FauxListage:
    def __init__(self, labels: list[dict]) -> None:
        self._labels = labels
        self.creations: list[str] = []
        self.nb_listages = 0

    def lister_labels(self) -> list[dict]:
        self.nb_listages += 1
        return list(self._labels)

    def creer_label(self, nom: str) -> str:
        self.creations.append(nom)
        nouvel_id = f"L{len(self._labels) + len(self.creations)}"
        self._labels.append({"id": nouvel_id, "name": nom})
        return nouvel_id


def test_resoudre_existant() -> None:
    listage = FauxListage([{"id": "L9", "name": "Agent/facture"}])
    r = ResolveurLibelles(REGISTRE, listage, run_id="run-1")
    assert r.resoudre("classification.facture") == "L9"


def test_cache_par_run() -> None:
    listage = FauxListage([{"id": "L9", "name": "Agent/facture"}])
    r = ResolveurLibelles(REGISTRE, listage, run_id="run-1")
    r.resoudre("classification.facture")
    r.resoudre("classification.facture")
    assert listage.nb_listages == 1


def test_creation_si_absent() -> None:
    listage = FauxListage([])
    r = ResolveurLibelles(REGISTRE, listage, run_id="run-1")
    id_trouve = r.resoudre("classification.facture")
    assert listage.creations == ["Agent/facture"]
    assert id_trouve.startswith("L")
    # second appel : servi par le cache, pas de re-création
    assert r.resoudre("classification.facture") == id_trouve
    assert len(listage.creations) == 1


def test_nfc_a_la_lecture() -> None:
    nfd = unicodedata.normalize("NFD", "Agent/traité")
    listage = FauxListage([{"id": "L7", "name": nfd}])
    r = ResolveurLibelles(REGISTRE, listage, run_id="run-1")
    assert r.resoudre("suivi.traite") == "L7"
    assert listage.creations == []


def test_cle_inconnue() -> None:
    r = ResolveurLibelles(REGISTRE, FauxListage([]), run_id="run-1")
    with pytest.raises(CleInconnueError):
        r.resoudre("inexistant.cle")


def test_libelle_physique_invalide() -> None:
    with pytest.raises(LibelleInvalideError):
        ResolveurLibelles({"suivi.x": "PasAgent/x"}, FauxListage([]), run_id="run-1")


def test_libelles_systeme_en_dur() -> None:
    listage = FauxListage([{"id": "SPAM", "name": "SPAM"}, {"id": "INBOX", "name": "INBOX"}])
    r = ResolveurLibelles({}, listage, run_id="run-1")
    assert r.resoudre_systeme("SPAM") == "SPAM"
    assert r.resoudre_systeme("INBOX") == "INBOX"

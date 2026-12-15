"""Runtime label resolution (TSK12): logical key -> Gmail labelId via `list_labels`,
per-run cache, create-if-absent, NFC normalization on read (D6).

Physical label names never appear in code: only logical keys. System labels (SPAM, INBOX)
are the only hard-coded ASCII names.
"""

import re
import unicodedata
from typing import Any, Protocol

_PREFIXE_AGENT = "Agent/"
_SYSTEME = {"SPAM", "INBOX"}
_PATTERN_CLE = re.compile(r"^[a-z0-9-]+\.[a-z0-9-]+$")


class CleInconnueError(KeyError):
    """Logical key absent from the registry."""


class LibelleInvalideError(ValueError):
    """Physical label invalid (not under Agent/ and not a system label)."""


class ListageLibelles(Protocol):
    """Label listing/creation backend (the worker's tool layer in prod, mocked in tests)."""

    def lister_labels(self) -> list[dict[str, Any]]: ...

    def creer_label(self, nom: str) -> str: ...


def _nfc(texte: str) -> str:
    return unicodedata.normalize("NFC", texte)


class ResolveurLibelles:
    """Resolves logical keys to Gmail labelIds for one run (cache per instance = per run)."""

    def __init__(
        self,
        registre: dict[str, str],
        listage: ListageLibelles,
        *,
        run_id: str,
    ) -> None:
        for cle, libelle in registre.items():
            if _PATTERN_CLE.fullmatch(cle) is None:
                raise LibelleInvalideError(f"clé logique invalide : {cle!r}")
            if not libelle.startswith(_PREFIXE_AGENT) and libelle not in _SYSTEME:
                raise LibelleInvalideError(f"libellé physique invalide : {libelle!r}")
        self._registre = {cle: _nfc(lib) for cle, lib in registre.items()}
        self._listage = listage
        self.run_id = run_id
        self._cache: dict[str, str] = {}

    def resoudre(self, cle_logique: str) -> str:
        """labelId for a logical key; creates the label in Gmail when absent."""
        if cle_logique in self._cache:
            return self._cache[cle_logique]
        if cle_logique not in self._registre:
            raise CleInconnueError(cle_logique)
        nom = self._registre[cle_logique]
        for label in self._listage.lister_labels():
            if _nfc(str(label.get("name", ""))) == nom:
                self._cache[cle_logique] = str(label["id"])
                return self._cache[cle_logique]
        id_cree = self._listage.creer_label(nom)
        self._cache[cle_logique] = id_cree
        return id_cree

    def resoudre_systeme(self, nom: str) -> str:
        """System labels (SPAM, INBOX) are hard-coded ASCII ids, never created."""
        if nom not in _SYSTEME:
            raise LibelleInvalideError(f"libellé système inconnu : {nom!r}")
        return nom

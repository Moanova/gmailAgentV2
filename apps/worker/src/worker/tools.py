"""Worker-side Gmail tool layer (TSK15).

Least privilege: only the allow-listed tools are callable; the `search_threads` query is
imposed by the code (D54), never taken from the agent. In dry-run (rule E) label writes are
logged, not executed. Anti-loop ceilings guard tool calls; `list_labels` is cached per run.
"""

from typing import Any, Protocol

ALLOW_LIST: frozenset[str] = frozenset(
    {"search_threads", "get_thread", "get_message", "label_message", "list_labels"}
)

REQUETE_SEARCH_IMPOSEE = "in:unread"

PLAFOND_APPELS_OUTILS = 500


class OutilNonAutoriseError(RuntimeError):
    """Tool outside the allow-list."""


class PlafondDepasseError(RuntimeError):
    """Anti-loop ceiling reached for this run."""


class ConnecteurGmail(Protocol):
    """Gmail connector (Studio built-in) as seen by the worker; mocked in tests."""

    def appeler(self, outil: str, **args: Any) -> dict[str, Any]: ...


class OutilsGmail:
    """Allow-listed, guarded access to the Gmail tools for one run."""

    def __init__(
        self,
        *,
        connecteur: ConnecteurGmail,
        mode: str,
        run_id: str,
        plafond_appels: int = PLAFOND_APPELS_OUTILS,
    ) -> None:
        if mode not in ("dry-run", "reel"):
            raise ValueError(f"mode inconnu : {mode!r}")
        self._connecteur = connecteur
        self._mode = mode
        self.run_id = run_id
        self._plafond = plafond_appels
        self._nb_appels = 0
        self._cache_labels: list[dict[str, Any]] | None = None
        self.journal_dry_run: list[tuple[str, dict[str, Any]]] = []

    def appeler(self, outil: str, **args: Any) -> dict[str, Any]:
        if outil not in ALLOW_LIST:
            raise OutilNonAutoriseError(f"outil hors allow-list : {outil!r}")
        self._nb_appels += 1
        if self._nb_appels > self._plafond:
            raise PlafondDepasseError(
                f"plafond de {self._plafond} appels d'outils dépassé (run {self.run_id})"
            )
        if outil == "search_threads":
            args["query"] = REQUETE_SEARCH_IMPOSEE
        if outil == "label_message" and self._mode == "dry-run":
            self.journal_dry_run.append((outil, dict(args)))
            return {"dry_run": True, "outil": outil, "args": args}
        return self._connecteur.appeler(outil, **args)

    def lister_labels(self) -> list[dict[str, Any]]:
        """`list_labels` cached for the whole run."""
        if self._cache_labels is None:
            self._cache_labels = list(self.appeler("list_labels").get("labels", []))
        return self._cache_labels

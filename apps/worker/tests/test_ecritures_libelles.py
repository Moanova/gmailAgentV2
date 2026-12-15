"""TSK19: label writes — idempotent (only missing labels are written), executed in
`mode: reel`, only journaled in dry-run (rule E)."""

from worker.run_tri import _ecrire_libelles


class FauxOutils:
    def __init__(self, labels_actuels: dict[str, list[str]], mode: str = "reel") -> None:
        self._labels = labels_actuels
        self.mode = mode
        self.journal_dry_run: list = []
        self.appels: list = []

    def appeler(self, outil: str, **args):
        if outil == "get_message":
            self.appels.append((outil, args))
            return {"labelIds": self._labels.get(args["id"], [])}
        if outil == "label_message":
            if self.mode == "dry-run":
                self.journal_dry_run.append((outil, args))
                return {"dry_run": True}
            self.appels.append((outil, args))
            return {"ok": True}
        self.appels.append((outil, args))
        return {"ok": True}


class FauxResolveur:
    def resoudre(self, cle: str) -> str:
        return f"ID-{cle}"


def test_idempotent_label_deja_present() -> None:
    outils = FauxOutils({"m1": ["ID-suivi.traite"]})
    _ecrire_libelles(_deps(outils), "run-1", ["m1"], ["suivi.traite", "suivi.valide-spam"])
    ecrits = [a for a in outils.appels if a[0] == "label_message"]
    assert len(ecrits) == 1  # seul valide-spam manque
    assert ecrits[0][1]["ajouter"] == ["ID-suivi.valide-spam"]


def test_mode_reel_execute() -> None:
    outils = FauxOutils({}, mode="reel")
    _ecrire_libelles(_deps(outils), "run-1", ["m1"], ["suivi.traite"])
    assert ("label_message", {"id": "m1", "ajouter": ["ID-suivi.traite"]}) in outils.appels
    assert outils.journal_dry_run == []


def test_dry_run_journalise_sans_executer() -> None:
    outils = FauxOutils({}, mode="dry-run")
    _ecrire_libelles(_deps(outils), "run-1", ["m1"], ["suivi.traite"])
    assert outils.journal_dry_run == [("label_message", {"id": "m1", "ajouter": ["ID-suivi.traite"]})]
    assert not [a for a in outils.appels if a[0] == "label_message"]


def _deps(outils):
    from worker.run_tri import DependancesRun
    from sqlmodel import Session

    class SessVide:
        pass

    return DependancesRun(outils=outils, appels=None, session=None, resolveur=FauxResolveur())

"""TSK24: the run-tri workflow is discovered by the worker and delegates to orchestrer_run."""

import mistralai.workflows as workflows


def test_workflow_run_tri_decouvert() -> None:
    classes = workflows.discover_all_workflows_in_package("worker.workflows")
    noms = [workflows.get_workflow_definition(c).name for c in classes]
    assert "run-tri" in noms


def test_activite_run_tri_delegue_a_orchestrer(monkeypatch) -> None:
    import worker.run_tri as run_tri
    from worker.workflows import run_tri as wf

    appel = {}

    def faux_orchestrer(deps, *, mode, run_id):
        appel["mode"] = mode
        appel["run_id"] = run_id
        from contracts import RapportFinal, Meta
        return RapportFinal(meta=Meta(run_id=run_id, etape="run", agent="orchestrateur"), statut_global="succes")

    monkeypatch.setattr(run_tri, "orchestrer_run", faux_orchestrer)
    monkeypatch.setattr(wf, "_construire_deps", lambda run_id, mode: object())
    import asyncio

    resultat = asyncio.run(wf.activite_run_tri({"mode": "dry-run", "run_id": "r1"}))
    assert appel == {"mode": "dry-run", "run_id": "r1"}
    assert resultat["statut_global"] == "succes"

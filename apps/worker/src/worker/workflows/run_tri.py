"""Workflow `run-tri` (TSK24): durable sorting run, steps 0-6 via orchestrer_run (TSK18).

Discovered by the worker entrypoint; started manually (API/UI, TSK21-22) or by the cron
schedule (TSK24).
"""

from typing import Any

from pydantic import BaseModel

import mistralai.workflows as workflows

import worker.run_tri as run_tri


class RunTriInput(BaseModel):
    mode: str = "dry-run"
    run_id: str | None = None


def _construire_deps(run_id: str, mode: str) -> run_tri.DependancesRun:
    """Production dependencies (DB session, Gmail tools, agents client, label resolver);
    connectors/services are wired at deployment."""
    from db.engine import session as prod_session
    from labels import ResolveurLibelles
    from worker.agents_client import AppelsAgents
    from worker.tools import OutilsGmail

    return run_tri.DependancesRun(
        outils=OutilsGmail(connecteur=None, mode=mode, run_id=run_id),
        appels=AppelsAgents(service=None),
        session=prod_session(),
        resolveur=ResolveurLibelles({}, None, run_id=run_id),
    )


@workflows.activity()
async def activite_run_tri(input: dict[str, Any]) -> dict[str, Any]:
    """One activity for the whole run: delegates to orchestrer_run (TSK18)."""
    import uuid

    run_id = input.get("run_id") or uuid.uuid4().hex
    mode = input.get("mode", "dry-run")
    deps = _construire_deps(run_id, mode)
    rapport = run_tri.orchestrer_run(deps, mode=mode, run_id=run_id)
    return rapport.model_dump(mode="json")


@workflows.workflow.define(name="run-tri")
class RunTriWorkflow:
    @workflows.workflow.entrypoint
    async def run(self, input: RunTriInput) -> dict[str, Any]:
        return await activite_run_tri(input.model_dump())

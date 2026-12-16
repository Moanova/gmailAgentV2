"""Workflow `run-tri` (TSK24): durable sorting run, steps 0-6 via orchestrer_run (TSK18).

Discovered by the worker entrypoint; started manually (API/UI, TSK21-22) or by the cron
schedule (TSK24). Temporal sandbox rule: this module imports nothing non-deterministic at
module level — all heavy imports live inside the activity body (activities run outside the
sandbox).
"""

from typing import Any

from pydantic import BaseModel

import mistralai.workflows as workflows


class RunTriInput(BaseModel):
    mode: str = "dry-run"
    run_id: str | None = None


def _construire_deps(run_id: str, mode: str):
    """Production dependencies; imported here (activity context, outside the workflow sandbox)."""
    from db.engine import session as prod_session
    from labels import ResolveurLibelles
    from worker.agents_client import AppelsAgents
    from worker.run_tri import DependancesRun
    from worker.service_agents import service_agents_prod_depuis_env
    from worker.tools import OutilsGmail

    return DependancesRun(
        outils=OutilsGmail(connecteur=None, mode=mode, run_id=run_id),
        appels=AppelsAgents(service=service_agents_prod_depuis_env()),
        session=prod_session(),
        resolveur=ResolveurLibelles({}, None, run_id=run_id),
    )


@workflows.activity()
async def activite_run_tri(input: dict[str, Any]) -> dict[str, Any]:
    """One activity for the whole run: delegates to orchestrer_run (TSK18)."""
    import uuid

    import worker.run_tri as run_tri

    run_id = input.get("run_id") or uuid.uuid4().hex
    mode = input.get("mode", "dry-run")
    deps = _construire_deps(run_id, mode)
    rapport = run_tri.orchestrer_run(deps, mode=mode, run_id=run_id)
    return rapport.model_dump(mode="json")


@workflows.workflow.define(name="run-tri", on_behalf_of=True)
class RunTriWorkflow:
    @workflows.workflow.entrypoint
    async def run(self, input: RunTriInput) -> dict[str, Any]:
        return await activite_run_tri(input.model_dump())

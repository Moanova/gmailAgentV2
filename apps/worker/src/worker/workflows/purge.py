"""Workflow `purge` (TSK25): weekly purge of detailed run data (D14).

Discovered by the worker entrypoint; started by a weekly cron schedule. Temporal sandbox
rule: this module imports nothing non-deterministic at module level — all heavy imports
live inside the activity body (activities run outside the sandbox).
"""

from typing import Any

from pydantic import BaseModel

import mistralai.workflows as workflows


class PurgeInput(BaseModel):
    retention_historique_jours: int = 365


def _purger_en_prod(input: dict[str, Any]) -> dict[str, Any]:
    """Production purge; imported here (activity context, outside the workflow sandbox)."""
    from db.engine import session as prod_session

    from worker.purge import purger

    with prod_session() as session:
        return purger(
            session,
            retention_historique_jours=int(input.get("retention_historique_jours", 365)),
        )


@workflows.activity()
async def activite_purge(input: dict[str, Any]) -> dict[str, Any]:
    return _purger_en_prod(input)


@workflows.workflow.define(name="purge")
class PurgeWorkflow:
    @workflows.workflow.entrypoint
    async def run(self, input: PurgeInput) -> dict[str, Any]:
        return await activite_purge(input.model_dump())

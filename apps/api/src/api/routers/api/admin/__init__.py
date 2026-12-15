"""Admin configuration API (TSK13): authenticated group, caller required (platform gateway auth)."""

from fastapi import HTTPException, params
from utils.mistral import caller_credentials


def _require_caller() -> None:
    if caller_credentials() is None:
        raise HTTPException(status_code=401, detail="authentification requise")


segment = "admin"

dependencies: tuple[params.Depends, ...] = (params.Depends(_require_caller),)

"""Admin endpoints: labels/settings CRUD with history, label migration (TSK13)."""


from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from api.admin import service
from api.admin.service import ConfigInvalideError, SessionDB

router = APIRouter()


class LibelleBody(BaseModel):
    libelle: str
    description: str = ""


class LibelleOut(BaseModel):
    cle_logique: str
    libelle: str
    description: str = ""


class SettingBody(BaseModel):
    valeur: str


class SettingOut(BaseModel):
    cle: str
    valeur: str


class MigrerBody(BaseModel):
    nouveau_libelle: str


class HistoriqueOut(BaseModel):
    id: int
    table: str
    cle: str
    ancienne_valeur: str
    nouvelle_valeur: str
    timestamp: str
    acteur: str


@router.get("/libelles")
def get_libelles(session: SessionDB) -> dict[str, dict[str, str]]:
    return service.lister_libelles(session)


@router.put("/libelles/{cle}")
def put_libelle(cle: str, body: LibelleBody, session: SessionDB) -> LibelleOut:
    try:
        l = service.put_libelle(session, cle, body.libelle, body.description)
    except ConfigInvalideError as e:
        raise HTTPException(status_code=400, detail=str(e)) from e
    return LibelleOut(cle_logique=l.cle_logique, libelle=l.libelle_physique, description=l.description)


@router.post("/libelles/{cle}/migrer")
def migrer_libelle(cle: str, body: MigrerBody, session: SessionDB) -> LibelleOut:
    try:
        l = service.migrer_libelle(session, cle, body.nouveau_libelle)
    except ConfigInvalideError as e:
        raise HTTPException(status_code=400, detail=str(e)) from e
    return LibelleOut(cle_logique=l.cle_logique, libelle=l.libelle_physique)


@router.get("/settings")
def get_settings(session: SessionDB) -> dict[str, dict[str, str]]:
    return service.lister_settings(session)


@router.put("/settings/{cle}")
def put_setting(cle: str, body: SettingBody, session: SessionDB) -> SettingOut:
    s = service.put_setting(session, cle, body.valeur)
    return SettingOut(cle=s.cle, valeur=s.valeur)


@router.get("/config-history")
def get_history(session: SessionDB) -> list[HistoriqueOut]:
    return [HistoriqueOut(**h) for h in service.lister_historique(session)]

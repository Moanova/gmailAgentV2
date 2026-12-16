"""Pydantic contracts for inter-step exchanges of the sorting run.

Common envelope `meta` (run_id, etape, agent, timestamp) plus the step syntheses
(spam, classification), the run summary and the final report. JSON serialization of
these models feeds Postgres checkpoints and the final report.
"""

import re
from datetime import UTC, datetime
from typing import Annotated, Literal, Union

from pydantic import BaseModel, ConfigDict, Field, field_validator

Urgence = Literal["haute", "moyenne", "basse"]

StatutClassification = Literal["synthese", "aucun_message", "echec_technique"]
StatutSpam = Literal["deplaces", "aucun_message", "echec_technique"]

AGENT_CLASSIFICATION = "classification"
AGENT_SPAM = "spam"

_PATTERN_EMPREINTE = r"^[0-9a-f]{64}$"
_PATTERN_MESSAGE_ID_RFC = r"^[^<>\s]+@[^<>\s]+$"
_PATTERN_CLE_LOGIQUE = r"^[a-z0-9-]+\.[a-z0-9-]+$"


class Meta(BaseModel):
    """Common envelope of every step synthesis."""

    model_config = ConfigDict(extra="forbid")

    run_id: str = Field(min_length=1)
    etape: str = Field(min_length=1)
    agent: str = Field(min_length=1)
    timestamp: datetime = Field(default_factory=lambda: datetime.now(UTC))


class MessageLu(BaseModel):
    """Message read by an agent, as reported in a synthesis."""

    model_config = ConfigDict(extra="forbid")

    id: str = Field(min_length=1)
    objet: str = Field(min_length=1)
    expediteur: str = Field(min_length=1)
    motif: str = Field(min_length=1)


class MessageClasse(MessageLu):
    """Classified message, with dedup keys (RFC Message-ID, SHA-256 fingerprint)."""

    categorie: str = Field(pattern=_PATTERN_CLE_LOGIQUE)
    urgence: Urgence
    message_id_rfc: str = Field(pattern=_PATTERN_MESSAGE_ID_RFC)
    empreinte: str = Field(pattern=_PATTERN_EMPREINTE)


class SyntheseSpam(BaseModel):
    """Synthesis of the spam step."""

    model_config = ConfigDict(extra="forbid")

    agent: Literal["spam"] = AGENT_SPAM
    statut: StatutSpam
    messages: list[MessageLu]
    erreur: str | None = None
    meta: Meta


class SyntheseClassification(BaseModel):
    """Synthesis of the classification step."""

    model_config = ConfigDict(extra="forbid")

    agent: Literal["classification"] = AGENT_CLASSIFICATION
    statut: StatutClassification
    messages: list[MessageClasse]
    erreur: str | None = None
    meta: Meta


SyntheseEtape = Annotated[
    Union[SyntheseSpam, SyntheseClassification],
    Field(discriminator="agent"),
]

_EntiersNonNegatifs = Annotated[int, Field(ge=0)]


class ResumeRun(BaseModel):
    """Aggregated summary of a run, computed deterministically from validated syntheses."""

    model_config = ConfigDict(extra="forbid")

    par_categorie: dict[str, _EntiersNonNegatifs] = Field(default_factory=dict)
    par_urgence: dict[str, _EntiersNonNegatifs] = Field(default_factory=dict)
    spam_deplaces: int = Field(default=0, ge=0)
    doublons: int = Field(default=0, ge=0)

    @field_validator("par_categorie")
    @classmethod
    def _cles_logiques(cls, valeur: dict[str, int]) -> dict[str, int]:
        for cle in valeur:
            if re.fullmatch(_PATTERN_CLE_LOGIQUE, cle) is None:
                raise ValueError(f"invalid category key: {cle!r}")
        return valeur

    @field_validator("par_urgence")
    @classmethod
    def _urgences_valides(cls, valeur: dict[str, int]) -> dict[str, int]:
        valides = {"haute", "moyenne", "basse"}
        for cle in valeur:
            if cle not in valides:
                raise ValueError(f"invalid urgency: {cle!r}")
        return valeur


class RapportFinal(BaseModel):
    """Aggregated report of the sorting run, returned to the user."""

    model_config = ConfigDict(extra="forbid")

    meta: Meta
    synthese_spam: SyntheseSpam | None = None
    synthese_classification: SyntheseClassification | None = None
    nb_doublons: int = Field(default=0, ge=0)
    resume: ResumeRun | None = None
    statut_global: Literal["succes", "echec_partiel"]
    etape_fautive: str | None = None

"""Pydantic contracts of the gmailAgent v2 sorting run."""

from contracts.models import (
    AGENT_CLASSIFICATION,
    AGENT_SPAM,
    MessageClasse,
    MessageLu,
    Meta,
    RapportFinal,
    ResumeRun,
    SyntheseClassification,
    SyntheseEtape,
    SyntheseSpam,
    Urgence,
)
from contracts.schemas import AgentInconnuError, schema_agent_strict

__all__ = [
    "AGENT_CLASSIFICATION",
    "AGENT_SPAM",
    "AgentInconnuError",
    "MessageClasse",
    "MessageLu",
    "Meta",
    "RapportFinal",
    "ResumeRun",
    "SyntheseClassification",
    "SyntheseEtape",
    "SyntheseSpam",
    "Urgence",
    "schema_agent_strict",
]

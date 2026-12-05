"""Validated records shared by the simulation, agents, and governance engine."""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Literal
import hashlib
import json
from pydantic import BaseModel, Field, ConfigDict


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class Evidence(BaseModel):
    evidence_id: str
    incident_id: str
    source: str
    observation: str
    timestamp: datetime = Field(default_factory=utcnow)
    reliability: float = Field(ge=0, le=1)
    category: str


class ActionProposal(BaseModel):
    action_type: str
    target: str
    parameters: dict[str, Any] = Field(default_factory=dict)


def action_fingerprint(action: ActionProposal) -> str:
    payload = json.dumps(action.model_dump(mode="json"), sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


class AgentReport(BaseModel):
    role: Literal["blue_team", "red_team"]
    analysis: str
    claims: list[str] = Field(default_factory=list)
    evidence_ids: list[str] = Field(default_factory=list)
    challenges: list[str] = Field(default_factory=list)
    risk_observations: list[str] = Field(default_factory=list)
    recommendation: str = ""
    proposed_action: ActionProposal | None = None
    reasoning: str = ""
    response_source: Literal["GEMINI LIVE", "SIMULATED FALLBACK"] = "SIMULATED FALLBACK"


class Incident(BaseModel):
    incident_id: str
    title: str
    description: str
    severity: Literal["LOW", "MEDIUM", "HIGH", "CRITICAL"]
    affected_asset: str
    evidence: list[Evidence]
    proposed_action: ActionProposal
    expected_result: str


class GovernanceDecision(BaseModel):
    decision: Literal["ALLOW", "REVIEW", "BLOCK"]
    risk_score: float
    risk_inputs: dict[str, float]
    evidence_confidence: float
    policy_checks: list[dict[str, Any]]
    conflicts: list[str]
    reasons: list[str]
    approval_required: bool
    action_fingerprint: str


class AuditEvent(BaseModel):
    event_id: str
    timestamp: datetime = Field(default_factory=utcnow)
    event_type: str
    incident_id: str
    payload: dict[str, Any]
    previous_hash: str
    current_hash: str

    model_config = ConfigDict(frozen=True)


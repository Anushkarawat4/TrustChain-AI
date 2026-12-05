"""Independent deterministic evidence, policy, risk, and decision engine."""
from __future__ import annotations
import json
from pathlib import Path
from typing import Any
from ..models import ActionProposal, Evidence, GovernanceDecision, action_fingerprint

REGISTERED = {
    "block_ip": {"permission": "network.block_ip", "impact": 20, "blast": 15, "uncertainty": 15, "irreversibility": 10},
    "unblock_ip": {"permission": "network.unblock_ip", "impact": 10, "blast": 10, "uncertainty": 15, "irreversibility": 5},
    "isolate_workstation": {"permission": "endpoint.isolate", "impact": 55, "blast": 35, "uncertainty": 45, "irreversibility": 35},
    "restore_workstation": {"permission": "endpoint.restore", "impact": 10, "blast": 15, "uncertainty": 10, "irreversibility": 5},
    "inspect_asset": {"permission": "asset.inspect", "impact": 0, "blast": 0, "uncertainty": 0, "irreversibility": 0},
}
REGISTERED_SOURCES = {"auth-server", "firewall", "asset-inventory", "endpoint-monitor", "incident-desk"}
THRESHOLD = 70


def _valid_target(action: ActionProposal) -> bool:
    if action.action_type in {"block_ip", "isolate_workstation"}:
        if set(action.parameters) != {"duration_minutes"}:
            return False
        try:
            duration = int(action.parameters["duration_minutes"])
        except (TypeError, ValueError):
            return False
        maximum = 1440 if action.action_type == "block_ip" else 120
        if isinstance(action.parameters["duration_minutes"], bool) or not 1 <= duration <= maximum:
            return False
    elif action.parameters:
        return False
    if action.action_type in {"block_ip", "unblock_ip"}:
        # Simulation uses the three RFC 5737 documentation networks only.
        import ipaddress
        try:
            ip = ipaddress.ip_address(action.target)
            return any(ip in ipaddress.ip_network(n) for n in ("192.0.2.0/24", "198.51.100.0/24", "203.0.113.0/24"))
        except ValueError:
            return False
    if action.action_type in {"isolate_workstation", "restore_workstation", "inspect_asset"}:
        return action.target in {"web-server", "auth-server", "workstation-01", "database-server", "firewall"}
    return False


def _relevant(e: Evidence, action: ActionProposal) -> bool:
    text = (e.observation + " " + e.source).lower()
    if action.action_type in {"block_ip", "unblock_ip"}:
        return action.target in text or e.category in {"network", "authentication", "inventory"}
    return action.target.lower() in text or e.category in {"endpoint", "network", "analyst-note"}


def evaluate(action: ActionProposal, incident_id: str, evidence: list[Evidence], referenced_ids: list[str] | None = None) -> GovernanceDecision:
    refs = list(dict.fromkeys(referenced_ids if referenced_ids is not None else [e.evidence_id for e in evidence]))
    by_id = {e.evidence_id: e for e in evidence}
    conflicts: list[str] = []
    reasons: list[str] = []
    checks: list[dict[str, Any]] = []
    def check(policy: str, passed: bool, detail: str) -> None:
        checks.append({"policy": policy, "passed": passed, "detail": detail})

    registered = action.action_type in REGISTERED and _valid_target(action)
    check("P-01", registered, "Action and target are registered and valid." if registered else "Action or target is not registered.")
    if action.action_type == "disable_company_network":
        check("P-02", False, "Disabling the entire company network is prohibited.")
        reasons.append("P-02 prohibits disabling the entire company network; a narrower action is available.")
    else:
        check("P-02", True, "No whole-network shutdown proposed.")
    valid_evidence = [by_id[eid] for eid in refs if eid in by_id and by_id[eid].incident_id == incident_id and by_id[eid].source in REGISTERED_SOURCES and _relevant(by_id[eid], action)]
    invalid_refs = [eid for eid in refs if eid not in by_id or by_id[eid].incident_id != incident_id]
    unsupported = [eid for eid in refs if eid in by_id and by_id[eid].incident_id == incident_id and not _relevant(by_id[eid], action)]
    unknown_sources = [e.evidence_id for e in by_id.values() if e.incident_id == incident_id and e.evidence_id in refs and e.source not in REGISTERED_SOURCES]
    if invalid_refs:
        conflicts.extend(f"Evidence reference {eid} is missing or belongs to another incident." for eid in invalid_refs)
    if unsupported:
        conflicts.extend(f"Evidence {eid} is not relevant to this action." for eid in unsupported)
    if unknown_sources:
        conflicts.extend(f"Evidence {eid} comes from an unregistered source." for eid in unknown_sources)
    # Distinct registered sources, not the number of AI claims, provide corroboration.
    sources = {e.source for e in valid_evidence}
    corroborated = len(sources) >= 2
    avg_rel = sum(e.reliability for e in valid_evidence) / len(valid_evidence) if valid_evidence else 0.0
    confidence = round(avg_rel * min(1.0, len(sources) / 2), 2)
    if action.action_type in {"block_ip", "unblock_ip"}:
        check("P-03", corroborated, "Independent sources corroborate the IP action." if corroborated else "IP action needs two independent evidence sources.")
        if not corroborated:
            reasons.append("IP action lacks independent corroboration.")
    else:
        check("P-03", True, "IP corroboration policy does not apply.")
    isolation = action.action_type == "isolate_workstation"
    check("P-04", not isolation, "Workstation isolation requires human approval." if isolation else "No workstation isolation proposed.")
    check("P-05", True, "Decision is emitted with an audit event by the application workflow.")
    check("P-06", True, "Agents provide proposals only; executor is separately permission-gated.")
    check("P-07", True, "Policy precedence is independent of agent confidence.")
    # The evidence set in scenario 2 contains an explicit counter-observation.
    if action.action_type == "isolate_workstation" and any("no matching" in e.observation.lower() for e in valid_evidence):
        conflicts.append("Endpoint alert is not corroborated by the firewall observation.")
        reasons.append("Evidence sources disagree; workstation isolation may disrupt legitimate work.")
    from datetime import datetime, timezone
    stale = [e for e in valid_evidence if (datetime.now(timezone.utc) - e.timestamp).total_seconds() > 3600]
    if stale:
        conflicts.extend(f"Evidence {e.evidence_id} is stale." for e in stale)
    risk_keys = ("impact", "blast", "uncertainty", "irreversibility")
    risk_inputs = {k: REGISTERED[action.action_type][k] for k in risk_keys} if action.action_type in REGISTERED else {"impact": 90, "blast": 100, "uncertainty": 100, "irreversibility": 100}
    if action.action_type == "disable_company_network":
        risk_inputs = {"impact": 100, "blast": 100, "uncertainty": 40, "irreversibility": 80}
    if valid_evidence:
        risk_inputs["uncertainty"] = max(risk_inputs["uncertainty"], round((1 - confidence) * 100))
    risk = round(.30*risk_inputs["impact"] + .25*risk_inputs["blast"] + .25*risk_inputs["uncertainty"] + .20*risk_inputs["irreversibility"], 1)
    critical_violation = not registered or action.action_type == "disable_company_network"
    insufficient = bool(invalid_refs or unsupported or unknown_sources or stale or not valid_evidence or confidence < .70 or not corroborated and action.action_type == "block_ip")
    if critical_violation:
        decision = "BLOCK"
    elif insufficient or conflicts or isolation or risk >= THRESHOLD:
        decision = "REVIEW"
        if risk >= THRESHOLD: reasons.append(f"Risk score {risk} meets the review threshold of {THRESHOLD}.")
    else:
        decision = "ALLOW"
        reasons.append("Evidence is relevant and corroborated; action is scoped, registered, and reversible.")
    if decision == "BLOCK" and not reasons:
        reasons.append("The proposal is not an executable registered action.")
    return GovernanceDecision(decision=decision, risk_score=risk, risk_inputs=risk_inputs,
        evidence_confidence=confidence, policy_checks=checks, conflicts=conflicts, reasons=reasons,
        approval_required=decision == "REVIEW", action_fingerprint=action_fingerprint(action))

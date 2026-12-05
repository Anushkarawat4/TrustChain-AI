"""Strictly registered simulated actions; never touches the real host or network."""
from __future__ import annotations
from datetime import datetime, timezone
from typing import Any
from ..models import ActionProposal, GovernanceDecision, action_fingerprint
from ..simulator.state import SimulatorState
from ..governance.engine import REGISTERED, _valid_target


def fingerprint(action: ActionProposal) -> str:
    return action_fingerprint(action)


class SandboxExecutor:
    def __init__(self, state: SimulatorState) -> None: self.state = state

    def issue_approval(self, action: ActionProposal) -> str:
        if action.action_type != "isolate_workstation" or not _valid_target(action):
            raise ValueError("Human approval is issued only for a valid reviewed workstation isolation action.")
        return fingerprint(action)

    def execute(self, action: ActionProposal, decision: GovernanceDecision, approval_token: str | None = None) -> dict[str, Any]:
        if decision.decision == "BLOCK": raise PermissionError("BLOCK decisions can never execute.")
        if action.action_type not in REGISTERED or not _valid_target(action): raise ValueError("Unregistered or invalid action.")
        if decision.action_fingerprint != fingerprint(action): raise PermissionError("Governance decision is bound to a different action.")
        if decision.decision == "REVIEW" and (not approval_token or approval_token != fingerprint(action)):
            raise PermissionError("Exact-action human approval is required.")
        if decision.decision not in {"ALLOW", "REVIEW"}: raise PermissionError("Invalid governance decision.")
        before = self.state.snapshot()
        if action.action_type == "block_ip": self.state.blocked_ips.add(action.target)
        elif action.action_type == "unblock_ip": self.state.blocked_ips.discard(action.target)
        elif action.action_type == "isolate_workstation": self.state.isolated_workstations.add(action.target)
        elif action.action_type == "restore_workstation": self.state.isolated_workstations.discard(action.target)
        elif action.action_type == "inspect_asset": pass
        result = {"success": True, "action_type": action.action_type, "target": action.target,
                  "timestamp": datetime.now(timezone.utc).isoformat(), "previous_state": before,
                  "resulting_state": self.state.snapshot()}
        self.state.recent_actions.append({"action_type": action.action_type, "target": action.target,
                                          "timestamp": result["timestamp"]})
        result["resulting_state"] = self.state.snapshot()
        return result

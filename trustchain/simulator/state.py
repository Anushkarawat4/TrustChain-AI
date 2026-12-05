"""Local-only NovaSecure simulator state. No real networking or host operations."""
from __future__ import annotations
from dataclasses import dataclass
from typing import Any
from ..models import Incident


@dataclass(frozen=True)
class ScenarioSeed:
    incident: Incident
    trust_score: int


class SimulatorState:
    def __init__(self) -> None:
        self.assets: dict[str, dict[str, str]] = {
            "web-server": {"status": "healthy", "type": "Web"},
            "auth-server": {"status": "healthy", "type": "Identity"},
            "workstation-01": {"status": "healthy", "type": "Endpoint"},
            "database-server": {"status": "healthy", "type": "Data"},
            "firewall": {"status": "active", "type": "Network"},
        }
        self.blocked_ips: set[str] = set()
        self.isolated_workstations: set[str] = set()
        self.recent_actions: list[dict[str, Any]] = []
        self.active_incident: str | None = None

    def snapshot(self) -> dict[str, Any]:
        return {"assets": {k: dict(v) for k, v in self.assets.items()},
                "blocked_ips": sorted(self.blocked_ips),
                "isolated_workstations": sorted(self.isolated_workstations),
                "recent_actions": [dict(a) for a in self.recent_actions],
                "active_incident": self.active_incident}

    def reset(self, incident_id: str | None = None) -> None:
        fresh = SimulatorState()
        self.assets, self.blocked_ips = fresh.assets, fresh.blocked_ips
        self.isolated_workstations, self.recent_actions = fresh.isolated_workstations, []
        self.active_incident = incident_id

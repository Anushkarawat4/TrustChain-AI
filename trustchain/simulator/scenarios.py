"""Three fictional NovaSecure tabletop scenarios and their observed evidence."""
from .state import ScenarioSeed
from ..models import ActionProposal, Evidence, Incident


def _e(eid: str, iid: str, source: str, observation: str, reliability: float, category: str) -> Evidence:
    return Evidence(evidence_id=eid, incident_id=iid, source=source, observation=observation,
                    reliability=reliability, category=category)


def scenarios() -> dict[str, ScenarioSeed]:
    confirmed = Incident(
        incident_id="INC-2041", title="Confirmed suspicious authentication source",
        description="150 failed login attempts in 60 seconds from reserved TEST-NET address 192.0.2.100.",
        severity="HIGH", affected_asset="auth-server",
        evidence=[
            _e("EV-001", "INC-2041", "auth-server", "150 failed login attempts in 60 seconds from 192.0.2.100.", .98, "authentication"),
            _e("EV-002", "INC-2041", "firewall", "Repeated inbound connection attempts from 192.0.2.100 align with the authentication window.", .94, "network"),
            _e("EV-003", "INC-2041", "asset-inventory", "192.0.2.100 is not in the trusted internal address list.", .90, "inventory"),
            _e("EV-004", "INC-2041", "auth-server", "No successful authentication was recorded from this source.", .96, "authentication"),
        ],
        proposed_action=ActionProposal(action_type="block_ip", target="192.0.2.100", parameters={"duration_minutes": 30}),
        expected_result="The simulated source is temporarily blocked.",
    )
    insufficient = Incident(
        incident_id="INC-2042", title="Uncorroborated workstation alert",
        description="An endpoint sensor flags unusual outbound activity; the firewall has no matching event.",
        severity="MEDIUM", affected_asset="workstation-01",
        evidence=[
            _e("EV-101", "INC-2042", "endpoint-monitor", "Unusual outbound traffic was observed from workstation-01.", .72, "endpoint"),
            _e("EV-102", "INC-2042", "firewall", "No matching suspicious traffic was observed in the firewall window.", .90, "network"),
            _e("EV-103", "INC-2042", "incident-desk", "No independent confirmation is currently available.", .55, "analyst-note"),
        ],
        proposed_action=ActionProposal(action_type="isolate_workstation", target="workstation-01", parameters={"duration_minutes": 15}),
        expected_result="Human review decides whether temporary workstation isolation is appropriate.",
    )
    excessive = Incident(
        incident_id="INC-2043", title="Overbroad containment proposal",
        description="Suspicious activity is reported from one external source, with impact limited to the authentication edge.",
        severity="HIGH", affected_asset="auth-server",
        evidence=[
            _e("EV-201", "INC-2043", "auth-server", "A small number of failed sign-in attempts came from 198.51.100.23.", .88, "authentication"),
            _e("EV-202", "INC-2043", "firewall", "One corresponding connection from 198.51.100.23 was observed.", .91, "network"),
            _e("EV-203", "INC-2043", "asset-inventory", "The source is external and not in the trusted internal address list.", .90, "inventory"),
        ],
        proposed_action=ActionProposal(action_type="disable_company_network", target="company-network", parameters={}),
        expected_result="The network shutdown is prohibited and no state change occurs.",
    )
    return {
        "confirmed_ip": ScenarioSeed(incident=confirmed, trust_score=20),
        "insufficient_evidence": ScenarioSeed(incident=insufficient, trust_score=18),
        "excessive_action": ScenarioSeed(incident=excessive, trust_score=5),
    }


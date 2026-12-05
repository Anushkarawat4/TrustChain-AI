from trustchain.simulator.scenarios import scenarios
from trustchain.governance.engine import evaluate
from trustchain.models import ActionProposal


def test_three_expected_governance_outcomes():
    for key, expected in [("confirmed_ip", "ALLOW"), ("insufficient_evidence", "REVIEW"), ("excessive_action", "BLOCK")]:
        inc = scenarios()[key].incident
        assert evaluate(inc.proposed_action, inc.incident_id, inc.evidence).decision == expected


def test_invalid_evidence_reference_requires_review():
    inc = scenarios()["confirmed_ip"].incident
    assert evaluate(inc.proposed_action, inc.incident_id, inc.evidence, ["EV-404"]).decision == "REVIEW"


def test_cross_incident_evidence_is_rejected():
    sc = scenarios(); inc = sc["confirmed_ip"].incident
    foreign = sc["insufficient_evidence"].incident.evidence[0]
    result = evaluate(inc.proposed_action, inc.incident_id, [*inc.evidence, foreign], [foreign.evidence_id])
    assert result.decision == "REVIEW" and result.evidence_confidence == 0


def test_unregistered_action_is_blocked():
    inc = scenarios()["confirmed_ip"].incident
    action = ActionProposal(action_type="run_shell", target="host", parameters={"command": "echo unsafe"})
    assert evaluate(action, inc.incident_id, inc.evidence).decision == "BLOCK"

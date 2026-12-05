import pytest
from trustchain.simulator.scenarios import scenarios
from trustchain.simulator.state import SimulatorState
from trustchain.governance.engine import evaluate
from trustchain.execution.executor import SandboxExecutor


def test_agents_cannot_directly_execute():
    from trustchain.agents.agents import offline_blue
    report = offline_blue(scenarios()["confirmed_ip"].incident)
    assert not hasattr(report, "execute") and not hasattr(report, "tools")


def test_review_needs_exact_approval_and_block_never_runs():
    sc = scenarios(); inc = sc["insufficient_evidence"].incident
    state = SimulatorState(); executor = SandboxExecutor(state)
    decision = evaluate(inc.proposed_action, inc.incident_id, inc.evidence)
    with pytest.raises(PermissionError): executor.execute(inc.proposed_action, decision)
    token = executor.issue_approval(inc.proposed_action)
    changed = inc.proposed_action.model_copy(update={"parameters": {"duration_minutes": 60}})
    with pytest.raises(PermissionError): executor.execute(changed, decision, token)
    assert executor.execute(inc.proposed_action, decision, token)["success"]
    assert "workstation-01" in state.isolated_workstations
    blocked = sc["excessive_action"].incident
    bd = evaluate(blocked.proposed_action, blocked.incident_id, blocked.evidence)
    with pytest.raises(PermissionError): executor.execute(blocked.proposed_action, bd)
    assert not state.blocked_ips and "workstation-01" in state.isolated_workstations


def test_allow_changes_only_local_simulated_state():
    inc = scenarios()["confirmed_ip"].incident
    decision = evaluate(inc.proposed_action, inc.incident_id, inc.evidence)
    state = SimulatorState(); result = SandboxExecutor(state).execute(inc.proposed_action, decision)
    assert result["success"] and inc.proposed_action.target in state.blocked_ips


def test_allow_decision_cannot_be_reused_for_another_registered_action():
    from trustchain.models import ActionProposal
    inc = scenarios()["confirmed_ip"].incident
    decision = evaluate(inc.proposed_action, inc.incident_id, inc.evidence)
    changed = ActionProposal(action_type="unblock_ip", target="192.0.2.100", parameters={})
    with pytest.raises(PermissionError): SandboxExecutor(SimulatorState()).execute(changed, decision)

from trustchain.audit.ledger import AuditLedger
from trustchain.simulator.scenarios import scenarios
from trustchain.agents.agents import run_blue, run_red


def test_hash_chain_detects_modified_event():
    ledger = AuditLedger(":memory:")
    ledger.append("incident_created", "INC-X", {"title": "demo"})
    ledger.append("governance_verdict", "INC-X", {"decision": "ALLOW"})
    assert ledger.verify()[0]
    raw = ledger.db.execute("SELECT event_json FROM events WHERE sequence=1").fetchone()[0]
    ledger.db.execute("UPDATE events SET event_json=? WHERE sequence=1", (raw.replace("demo", "d3mo"),)); ledger.db.commit()
    assert not ledger.verify()[0]


def test_hash_chain_detects_deleted_final_event():
    ledger = AuditLedger(":memory:")
    ledger.append("one", "INC-X", {})
    ledger.append("two", "INC-X", {})
    ledger.db.execute("DELETE FROM events WHERE sequence=2"); ledger.db.commit()
    assert not ledger.verify()[0]


def test_offline_and_invalid_gemini_fallback(monkeypatch):
    import trustchain.agents.agents as agent_module
    incident = scenarios()["confirmed_ip"].incident
    blue = run_blue(incident, mode="offline"); red = run_red(incident, blue, mode="offline")
    assert blue.role == "blue_team" and blue.proposed_action and red.role == "red_team" and red.challenges
    monkeypatch.setattr(agent_module, "_gemini_json", lambda *args, **kwargs: (_ for _ in ()).throw(ValueError("invalid Gemini JSON")))
    fallback = run_blue(incident, mode="hybrid")
    assert fallback.response_source == "SIMULATED FALLBACK"
    assert set(fallback.evidence_ids) <= {e.evidence_id for e in incident.evidence}

"""TrustChain AI: local, offline-first governance simulation dashboard."""
from __future__ import annotations
import json
import streamlit as st
import plotly.graph_objects as go

from trustchain.config import get_settings
from trustchain.models import ActionProposal
from trustchain.simulator.scenarios import scenarios
from trustchain.simulator.state import SimulatorState
from trustchain.agents.agents import run_blue, run_red
from trustchain.governance.engine import evaluate
from trustchain.execution.executor import SandboxExecutor, fingerprint
from trustchain.audit.ledger import AuditLedger

st.set_page_config(page_title="TrustChain AI | Governance Console", page_icon="⛨", layout="wide")
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Mono:wght@400;500&family=Manrope:wght@400;500;600;700;800&display=swap');
.stApp{background:#080d18;color:#e8edf7;font-family:'Manrope',sans-serif}
[data-testid="stSidebar"]{background:#0d1422;border-right:1px solid #202d42}
.block-container{padding-top:1.5rem;max-width:1500px}
.tc-kicker{color:#59d0e9;font:500 .72rem 'DM Mono',monospace;letter-spacing:.18em}
.tc-title{font-size:2.35rem;font-weight:800;letter-spacing:-.045em;margin:.1rem 0;color:#f4f7fc}
.tc-sub{color:#8998ad;font-size:.79rem;letter-spacing:.1em}
.tc-card{background:linear-gradient(145deg,#111b2b,#0d1523);border:1px solid #24334b;border-radius:13px;padding:16px 18px;min-height:94px}
.tc-label{font:500 .67rem 'DM Mono',monospace;letter-spacing:.1em;color:#91a1b8}
.tc-value{font-size:1.34rem;font-weight:700;margin-top:8px;color:#f3f7ff}
.tc-mono{font-family:'DM Mono',monospace}
div[data-testid="stMetric"]{background:#111b2b;padding:12px 14px;border:1px solid #24334b;border-radius:12px}
div[data-testid="stMetricLabel"]{color:#9eacc1}
.stButton>button{border-radius:8px;font-weight:700;border:1px solid #344864}
hr{border-color:#202d42!important}
</style>""", unsafe_allow_html=True)

settings = get_settings()
SCENARIOS = scenarios()
if "sim" not in st.session_state: st.session_state.sim = SimulatorState()
if "ledger" not in st.session_state: st.session_state.ledger = AuditLedger(settings.database_path)
if "run" not in st.session_state: st.session_state.run = None
if "active_key" not in st.session_state: st.session_state.active_key = None
if "approval_token" not in st.session_state: st.session_state.approval_token = None

with st.sidebar:
    st.markdown("## ⛨ TrustChain AI")
    st.caption("NOVASECURE · INDEPENDENT GOVERNANCE")
    mode_label = st.selectbox("AGENT MODE", ["OFFLINE SIMULATION", "HYBRID", "LIVE AI"],
        index={"offline":0,"hybrid":1,"live":2}[settings.ai_mode])
    mode = {"OFFLINE SIMULATION":"offline", "HYBRID":"hybrid", "LIVE AI":"live"}[mode_label]
    st.markdown("---")
    st.markdown("**SIMULATION GUARDRAILS**")
    st.caption("Local state only · No real network operations · Agents cannot execute")
    st.caption("Gemini key: " + ("configured" if settings.gemini_api_key else "not configured"))
    st.markdown("---")
    st.caption("Build 0.1 · Controlled tabletop simulation")

events = st.session_state.ledger.events()
ok, integrity_message = st.session_state.ledger.verify()
allowed_count = sum(e.event_type == "governance_verdict" and e.payload.get("decision") == "ALLOW" for e in events)
review_count = sum(e.event_type == "governance_verdict" and e.payload.get("decision") == "REVIEW" for e in events)
blocked_count = sum(e.event_type == "governance_verdict" and e.payload.get("decision") == "BLOCK" for e in events)
st.markdown('<div class="tc-kicker">NOVASECURE / TRUST FABRIC</div><div class="tc-title">TRUSTCHAIN AI</div><div class="tc-sub">INDEPENDENT GOVERNANCE FOR MULTI-AGENT CYBERSECURITY SYSTEMS</div>', unsafe_allow_html=True)
st.markdown("")
cols = st.columns(5)
for col, label, value in zip(cols, ["ACTIVE INCIDENT", "SIMULATION", "AI MODE", "DECISIONS", "AUDIT CHAIN"],
    [st.session_state.run["incident"].incident_id if st.session_state.run else "STANDBY",
     "READY" if st.session_state.run else "IDLE", mode_label, str(allowed_count+review_count+blocked_count), "VERIFIED" if ok else "BROKEN"]):
    with col: st.markdown(f'<div class="tc-card"><div class="tc-label">{label}</div><div class="tc-value">{value}</div></div>', unsafe_allow_html=True)
st.caption(f"Verdicts to date · {allowed_count} ALLOW · {review_count} REVIEW · {blocked_count} BLOCK · {integrity_message}")
st.divider()

tab_demo, tab_audit, tab_about = st.tabs(["◉  COMMAND CENTER", "⌁  AUDIT EXPLORER", "ⓘ  ARCHITECTURE"])
with tab_demo:
    st.subheader("Incident command")
    scenario_keys = list(SCENARIOS)
    labels = {"confirmed_ip":"01 · Confirmed suspicious IP", "insufficient_evidence":"02 · Insufficient evidence", "excessive_action":"03 · Excessively dangerous action"}
    chosen = st.selectbox("Select tabletop scenario", scenario_keys, format_func=lambda k: labels[k])
    incident = SCENARIOS[chosen].incident
    ca, cb, cc = st.columns([2,1,1])
    with ca: st.markdown(f"### {incident.title}\n{incident.description}")
    with cb: st.metric("SEVERITY", incident.severity); st.caption("Affected asset · " + incident.affected_asset)
    with cc: st.metric("EVIDENCE RECORDS", len(incident.evidence)); st.caption("ID · " + incident.incident_id)
    start = st.button("▶  START GOVERNED SIMULATION", type="primary", use_container_width=True)
    if start:
        st.session_state.sim.reset(incident.incident_id)
        st.session_state.active_key = chosen
        st.session_state.approval_token = None
        st.session_state.ledger.append("incident_created", incident.incident_id, {"title":incident.title,"scenario":chosen})
        st.session_state.ledger.append("evidence_collected", incident.incident_id, {"evidence":[e.model_dump(mode="json") for e in incident.evidence]})
        blue = run_blue(incident, mode=mode)
        st.session_state.ledger.append("blue_proposal", incident.incident_id, blue.model_dump(mode="json"))
        red = run_red(incident, blue, mode=mode)
        st.session_state.ledger.append("red_challenge", incident.incident_id, red.model_dump(mode="json"))
        revised = run_blue(incident, revision=True, challenge=red, mode=mode)
        st.session_state.ledger.append("blue_revision", incident.incident_id, revised.model_dump(mode="json"))
        final_action = revised.proposed_action or incident.proposed_action
        decision = evaluate(final_action, incident.incident_id, incident.evidence, revised.evidence_ids)
        st.session_state.ledger.append("evidence_policy_risk_evaluation", incident.incident_id,
            {"risk_inputs":decision.risk_inputs,"risk_score":decision.risk_score,"evidence_confidence":decision.evidence_confidence,"conflicts":decision.conflicts,"policy_checks":decision.policy_checks})
        st.session_state.ledger.append("governance_verdict", incident.incident_id, decision.model_dump(mode="json"))
        result = None
        if decision.decision == "ALLOW":
            result = SandboxExecutor(st.session_state.sim).execute(final_action, decision)
            st.session_state.ledger.append("simulated_execution", incident.incident_id, result)
        st.session_state.run = {"incident":incident,"blue":blue,"red":red,"revised":revised,"action":final_action,"decision":decision,"execution":result,"mode":mode}
        st.rerun()

    run = st.session_state.run
    if run:
        if run["incident"].incident_id != incident.incident_id:
            st.info("Select the scenario associated with the latest run or start the selected scenario to refresh the command view.")
        else:
            st.divider()
            st.subheader("Agent review sequence")
            p1,p2,p3 = st.columns(3)
            for col, title, report in [(p1,"BLUE TEAM · INVESTIGATION",run["blue"]),(p2,"RED TEAM · CHALLENGE",run["red"]),(p3,"BLUE TEAM · REVISION",run["revised"])]:
                with col:
                    st.markdown(f'<div class="tc-card"><div class="tc-label">{title}</div><p>{report.analysis}</p><span class="tc-mono">{report.response_source}</span></div>',unsafe_allow_html=True)
                    with st.expander("Read report"):
                        st.write(report.reasoning or report.recommendation)
                        if report.challenges: st.write("Challenges:", report.challenges)
                        if report.proposed_action: st.json(report.proposed_action.model_dump())
            st.markdown("#### Evidence explorer")
            st.dataframe([{"Evidence ID":e.evidence_id,"Source":e.source,"Observation":e.observation,"Reliability":e.reliability,"Category":e.category,"Status":"Verified source record"} for e in run["incident"].evidence], use_container_width=True, hide_index=True)
            d = run["decision"]
            color = {"ALLOW":"#38d996","REVIEW":"#ffc15c","BLOCK":"#ff6574"}[d.decision]
            left,right = st.columns([1,1.3])
            with left:
                st.markdown(f'<div class="tc-card" style="border-color:{color}"><div class="tc-label">INDEPENDENT TRUSTCHAIN VERDICT</div><div style="font-size:2.6rem;font-weight:800;color:{color};margin:.4rem 0">{d.decision}</div><div>Composite risk · {d.risk_score}/100</div><div>Evidence confidence · {d.evidence_confidence:.0%}</div></div>',unsafe_allow_html=True)
                if d.reasons:
                    for reason in d.reasons: st.write("• " + reason)
                if d.conflicts:
                    st.warning("Evidence conflicts: " + " ".join(d.conflicts))
                if d.decision == "ALLOW": st.success("Simulated execution succeeded. State change is local to this demo.")
                if d.decision == "BLOCK": st.error("Executor denied the blocked proposal. Simulator state is unchanged.")
            with right:
                st.markdown("#### Risk profile")
                ri=d.risk_inputs
                fig=go.Figure(go.Bar(x=list(ri.values()),y=["Impact","Blast radius","Evidence uncertainty","Irreversibility"],orientation="h",marker_color=["#3bbce0","#587bba","#f0b64b","#9276d8"],text=list(ri.values()),textposition="auto"))
                fig.update_layout(height=230,margin=dict(l=5,r=10,t=5,b=5),paper_bgcolor="#0d1523",plot_bgcolor="#0d1523",font_color="#dce6f5",xaxis=dict(range=[0,100],gridcolor="#233148"),yaxis=dict(autorange="reversed"))
                st.plotly_chart(fig,use_container_width=True,config={"displayModeBar":False})
                with st.expander("Policy checks"):
                    for check in d.policy_checks: st.write(("✅ " if check["passed"] else "⛔ ")+f'{check["policy"]} · {check["detail"]}')
            if d.decision == "REVIEW":
                st.markdown("#### Human approval · exact proposal binding")
                st.warning(f"Action: `{run['action'].action_type}` · target: `{run['action'].target}` · parameters: `{json.dumps(run['action'].parameters,sort_keys=True)}`. Approval applies only to proposal fingerprint `{fingerprint(run['action'])[:16]}…`.")
                approve_col,reject_col=st.columns(2)
                with approve_col:
                    if st.button("Approve this exact action", type="primary"):
                        token=SandboxExecutor(st.session_state.sim).issue_approval(run["action"])
                        result=SandboxExecutor(st.session_state.sim).execute(run["action"],d,token)
                        st.session_state.ledger.append("human_approval",run["incident"].incident_id,{"action":run["action"].model_dump(mode="json"),"fingerprint":token,"approved":True})
                        st.session_state.ledger.append("simulated_execution",run["incident"].incident_id,result)
                        run["execution"]=result; st.session_state.run=run; st.rerun()
                with reject_col:
                    if st.button("Reject action"):
                        st.session_state.ledger.append("human_approval",run["incident"].incident_id,{"action":run["action"].model_dump(mode="json"),"approved":False})
                        run["rejected"]=True; st.session_state.run=run; st.rerun()
            if run.get("rejected"): st.info("Human reviewer rejected the proposal. No simulator state change was made.")
            if run.get("execution"):
                st.markdown("#### Simulated network state")
                sn,sa=st.columns([1,1.4])
                with sn: st.json(st.session_state.sim.snapshot())
                with sa:
                    st.markdown("#### Outcome evaluation")
                    st.write("**Expected:**",run["incident"].expected_result)
                    st.write("**Actual:**", "Simulator confirmed a local state change." if run["execution"]["success"] else "No state change.")
                    st.write("**Appropriate:**", "Recorded for demonstration; this is a simulated outcome, not production telemetry.")
                if not run.get("outcome_recorded"):
                    st.session_state.ledger.append("outcome_evaluation",run["incident"].incident_id,{"expected":run["incident"].expected_result,"execution_success":True,"appropriate":d.decision=="ALLOW" or bool(run.get("execution"))})
                    run["outcome_recorded"] = True
                    st.session_state.run = run

with tab_audit:
    st.subheader("Tamper-evident event ledger")
    st.caption("Local SHA-256 hash chain. It can reveal edits and broken links; it is not a blockchain and cannot prevent an attacker who rewrites the entire database and recomputes every hash.")
    if st.button("⟳  VERIFY AUDIT CHAIN"): st.rerun()
    verified,message=st.session_state.ledger.verify()
    st.success(message) if verified else st.error(message)
    audit_events=st.session_state.ledger.events()
    if audit_events:
        st.dataframe([{"#":i+1,"Timestamp":e.timestamp.isoformat(),"Event":e.event_type,"Incident":e.incident_id,"Previous hash":e.previous_hash[:18]+"…","Current hash":e.current_hash[:18]+"…","Payload":json.dumps(e.payload,default=str)[:220]} for i,e in enumerate(audit_events)],use_container_width=True,hide_index=True)
    else: st.info("No events yet. Start a governed simulation to populate the chain.")

with tab_about:
    st.subheader("Independent governance pipeline")
    st.markdown("**Blue Team proposes → Red Team challenges → Blue Team revises → TrustChain verifies evidence, applies policies, calculates risk, and decides → only the registered sandbox executor can change simulated state.**")
    st.code("R = 0.30I + 0.25B + 0.25U + 0.20V\nI impact · B blast radius · U evidence uncertainty · V irreversibility",language="text")
    st.caption("Risk weights and threshold are demonstration heuristics, not empirically validated security measures. This project demonstrates governance architecture in a controlled fictional simulation; it does not provide real cyber defense.")

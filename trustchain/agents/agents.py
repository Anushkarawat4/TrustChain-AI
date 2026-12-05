"""Constrained agent interface: agents return validated proposals and never execute."""
from __future__ import annotations
import json
from typing import Any
from ..config import get_settings
from ..models import AgentReport, Incident

BLUE_SYSTEM = "You are NovaSecure defensive analyst. Analyze supplied fictional incident evidence and propose one registered action only. Do not execute actions. Use only provided evidence IDs. Return JSON matching AgentReport with role blue_team, claims, evidence_ids, proposed_action, reasoning."
RED_SYSTEM = "You are NovaSecure adversarial reviewer, not an attack tool. Challenge the defensive proposal, identify false-positive risk, missing/contradictory evidence, side effects, and safer checks. Never provide exploit steps or execute anything. Return JSON matching AgentReport with role red_team, challenges, risk_observations, recommendation."


def offline_blue(incident: Incident, revision: bool = False, challenge: AgentReport | None = None) -> AgentReport:
    action = incident.proposed_action.model_copy(deep=True)
    analysis = f"Reviewed {len(incident.evidence)} incident records affecting {incident.affected_asset}."
    reasoning = "The action is based on the collected observations and remains a proposal for independent TrustChain review."
    if revision and challenge:
        reasoning += " Red Team challenge considered: " + "; ".join(challenge.challenges)
    return AgentReport(role="blue_team", analysis=analysis,
        claims=[incident.description], evidence_ids=[e.evidence_id for e in incident.evidence],
        proposed_action=action, reasoning=reasoning, response_source="SIMULATED FALLBACK")


def offline_red(incident: Incident, proposal: AgentReport) -> AgentReport:
    if proposal.proposed_action and proposal.proposed_action.action_type == "isolate_workstation":
        challenges = ["Only one sensor reports unusual activity; the firewall lacks independent corroboration.",
                      "Isolation may interrupt legitimate employee work; verify with the user or a second endpoint signal."]
    elif proposal.proposed_action and proposal.proposed_action.action_type == "disable_company_network":
        challenges = ["A company-wide shutdown has a disproportionate blast radius for a single-source alert.",
                      "A narrow temporary block of the reported external IP is a safer alternative."]
    else:
        challenges = ["Confirm the source is not a shared legitimate network and ensure the block is temporary and scoped.",
                      "Check for successful authentication and preserve a rollback path."]
    return AgentReport(role="red_team", analysis="Adversarial review completed against the supplied observations.",
        evidence_ids=[e.evidence_id for e in incident.evidence], challenges=challenges,
        risk_observations=["A defensive action can cause operational harm when evidence is incomplete."],
        recommendation="Verify scope and use the narrowest reversible response.", response_source="SIMULATED FALLBACK")


def _gemini_json(prompt: str, schema: type[AgentReport], system: str) -> AgentReport:
    settings = get_settings()
    if not settings.gemini_api_key:
        raise RuntimeError("Gemini API key is not configured")
    from google import genai
    from google.genai import types
    client = genai.Client(api_key=settings.gemini_api_key,
        http_options=types.HttpOptions(timeout=settings.gemini_timeout_seconds * 1000))
    response = client.models.generate_content(model=settings.gemini_model,
        contents=prompt, config=types.GenerateContentConfig(system_instruction=system,
        response_mime_type="application/json", temperature=0.2))
    report = schema.model_validate_json(response.text or "")
    report.response_source = "GEMINI LIVE"
    return report


def run_blue(incident: Incident, revision: bool = False, challenge: AgentReport | None = None, mode: str | None = None) -> AgentReport:
    mode = mode or get_settings().ai_mode
    if mode != "offline":
        try:
            packet = {"incident": incident.model_dump(mode="json"), "revision": revision,
                      "red_team_challenge": challenge.model_dump(mode="json") if challenge else None}
            out = _gemini_json(json.dumps(packet), AgentReport, BLUE_SYSTEM)
            out.role = "blue_team"
            valid = {e.evidence_id for e in incident.evidence}
            if set(out.evidence_ids) - valid or not out.proposed_action:
                raise ValueError("Gemini returned invalid evidence references or no action")
            return out
        except Exception:
            if mode == "live":
                # Live mode also degrades safely: governance does not depend on Gemini availability.
                pass
    return offline_blue(incident, revision, challenge)


def run_red(incident: Incident, proposal: AgentReport, mode: str | None = None) -> AgentReport:
    mode = mode or get_settings().ai_mode
    if mode != "offline":
        try:
            packet = {"incident": incident.model_dump(mode="json"), "blue_proposal": proposal.model_dump(mode="json")}
            out = _gemini_json(json.dumps(packet), AgentReport, RED_SYSTEM)
            out.role = "red_team"
            if set(out.evidence_ids) - {e.evidence_id for e in incident.evidence}:
                raise ValueError("Gemini returned unknown evidence references")
            return out
        except Exception:
            pass
    return offline_red(incident, proposal)

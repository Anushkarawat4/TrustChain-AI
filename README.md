# TrustChain AI

**Let AI attack. Let AI defend. Let TrustChain decide.**

TrustChain AI is a local tabletop cybersecurity simulation demonstrating an independent governance layer between AI recommendations and action execution. Agents investigate and challenge; a deterministic engine authorizes registered simulated operations.

## Problem and approach

Autonomous defenders can recommend actions that are unsupported, overbroad, or operationally harmful. Blue Team investigates, Red Team challenges, Blue Team revises once, and TrustChain independently checks evidence, policies, conflicts, and risk. ALLOW executes automatically in the simulator, REVIEW requires exact-action human approval, and BLOCK cannot execute.

## Architecture

```text
Fictional incident and evidence → Blue proposal → Red challenge → Blue revision
→ evidence verification + policy checks + risk → ALLOW / REVIEW / BLOCK
→ registered local simulator executor → SQLite SHA-256 audit events + outcome
```

Agents have no tools and no executor reference. Only the executor changes simulator state. It accepts registered actions and bounded targets; it never invokes shell commands, real networking, or host firewall controls.

### Governance and risk

Policies are in `trustchain/governance/policies.json` and enforced in Python. Evidence IDs must exist and belong to the incident. Corroboration counts distinct sources; model claims are not observations. Critical policy violations take precedence over confidence.

The demo heuristic is `R = 0.30I + 0.25B + 0.25U + 0.20V` for normalized impact, blast radius, evidence uncertainty, and irreversibility. Risk at or above 70 causes REVIEW. These weights and threshold are demonstration heuristics, not validated measurements.

The local SQLite ledger links canonical event payloads with SHA-256 hashes. It is tamper-evident, not a blockchain, and cannot protect against an attacker who rewrites the full database and recomputes the chain.

## Demo scenarios

1. **Confirmed suspicious IP:** corroborated failed logins from reserved TEST-NET `192.0.2.100`; scoped temporary block should ALLOW.
2. **Insufficient evidence:** uncorroborated workstation alert; isolation should REVIEW and require explicit approval.
3. **Excessively dangerous action:** company-wide network shutdown should BLOCK under P-02.

Outcomes derive from policy and evidence checks, not scenario identifiers.

## Install and run on Windows

Requires Python 3.12 or later.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
streamlit run app.py
```

No API key is needed for **OFFLINE SIMULATION**. Select a scenario and press **START GOVERNED SIMULATION**. For REVIEW, inspect and approve or reject the exact action. Local SQLite events are saved in `trustchain.db`.

## Gemini modes

Set `GEMINI_API_KEY` in `.env`; optionally configure `GEMINI_MODEL` and `GEMINI_TIMEOUT_SECONDS`. **LIVE AI** attempts Gemini for both agents. **HYBRID** also attempts Gemini and uses validated fallback responses for missing keys, invalid JSON, invalid evidence references, unavailable SDK, or API failure. The interface labels responses `GEMINI LIVE` or `SIMULATED FALLBACK` accurately. Governance remains local and deterministic.

## Tests

```powershell
pytest
```

Tests cover expected verdicts, evidence validation, action registration, execution gating, exact approval binding, BLOCK enforcement, offline mode, fallback, and audit tampering. They make no Gemini or network calls.

## Stack and limits

Python, Streamlit, Pydantic, SQLite, `google-genai`, Plotly, pytest. This controlled fictional simulation does not protect real infrastructure, guarantee hallucination detection, or retrain agents. The audit chain is local. Gemini requires a user-provided key and service availability.

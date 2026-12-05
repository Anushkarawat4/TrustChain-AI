import fs from "node:fs/promises";
import path from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";

const workspaceDir = "C:/Users/anush/OneDrive/Desktop/spectov";
const buildDir = path.join(workspaceDir, ".trustchain-ppt-build");
const outDir = path.join(workspaceDir, "presentation-output");
const imagePath = "C:/Users/anush/.codex/generated_images/01a242e1-0891-7301-bdb2-e5a718f949b3/exec-941e9c72-fc4e-4f58-b86d-93b27adb9c3a.png";
const draftPath = path.join(buildDir, "TrustChain_AI_Project_Walkthrough.draft.pptx");
const finalPath = path.join(outDir, "TrustChain_AI_Project_Walkthrough_Final_v2.pptx");
const SKILL_DIR = "C:/Users/anush/.codex/plugins/cache/openai-primary-runtime/presentations/26.1204.10027/skills/presentations";
const NODE_MODULES = "C:/Program Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1204-27-0_26.1204.27.0_x64__3k8sg7r9htsxt/dependencies/node/node_modules";
const PYTHON = "C:/Program Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1204-27-0_26.1204.27.0_x64__3k8sg7r9htsxt/dependencies/python/python.exe";
const { Presentation, PresentationFile } = await import(pathToFileURL(path.join(NODE_MODULES, "@oai/artifact-tool/dist/artifact_tool.mjs")).href);
const { resolvePresentationFont, makeSpeakerNotesParagraphs, finalizePresentation } = await import(
  pathToFileURL(path.join(SKILL_DIR, "container_tools/artifact_tool_utils.mjs")).href
);
const FONT = resolvePresentationFont();
const C = {
  bg: "#08111F", bg2: "#0D1A2A", panel: "#112236", panel2: "#152A40",
  white: "#F3F7FC", text: "#DCE7F3", muted: "#9AAEC2", dim: "#6F849A",
  cyan: "#55D4EA", blue: "#6A9FF5", green: "#41D39A", amber: "#FFBF57",
  red: "#FF6877", line: "#28425B", darkGreen: "#0D332D", darkAmber: "#392C15", darkRed: "#3C202B",
};

await fs.mkdir(buildDir, { recursive: true });
await fs.mkdir(outDir, { recursive: true });
await fs.access(imagePath);
const p = Presentation.create({ slideSize: { width: 1280, height: 720 } });

function textbox(slide, name, text, x, y, w, h, size = 17, color = C.text, opts = {}) {
  const shape = slide.shapes.add({
    geometry: "textbox", name,
    position: { left: x, top: y, width: w, height: h },
    fill: "none", line: { style: "solid", fill: "none", width: 0 },
  });
  shape.text = text;
  shape.text.insets = 0;
  shape.text.style = {
    fontSize: `${size}pt`, fontFamily: FONT, color,
    bold: opts.bold ?? false,
    alignment: opts.align ?? "left",
    verticalAlignment: opts.valign ?? "middle",
    wrap: true,
  };
  return shape;
}

function rect(slide, name, x, y, w, h, fill = C.panel, stroke = C.line, radius = 14) {
  return slide.shapes.add({
    geometry: "roundRect", name, position: { left: x, top: y, width: w, height: h },
    fill, line: { style: "solid", fill: stroke, width: 1.2 }, borderRadius: radius,
  });
}

function rule(slide, name, x1, y1, x2, y2, color = C.line, width = 2) {
  return slide.shapes.add({ geometry: "line", name,
    position: { left: x1, top: y1, width: x2 - x1, height: y2 - y1 },
    fill: "none", line: { style: "solid", fill: color, width } });
}

function circle(slide, name, x, y, diameter, fill, label = "", labelColor = C.bg) {
  slide.shapes.add({ geometry: "ellipse", name: `${name}-shape`, position: { left: x, top: y, width: diameter, height: diameter }, fill, line: { style: "solid", fill, width: 1 } });
  if (label) textbox(slide, `${name}-label`, label, x, y + 1, diameter, diameter - 1, 14, labelColor, { bold: true, align: "center" });
}

function baseSlide(title, subtitle, section = "PROJECT WALKTHROUGH") {
  const slide = p.slides.add({ width: 1280, height: 720 });
  slide.background.fill = C.bg;
  textbox(slide, `section-${p.slides.items.length}`, section, 72, 32, 640, 20, 10, C.cyan, { bold: true });
  textbox(slide, `title-${p.slides.items.length}`, title.replace(/\.$/, ""), 72, 67, 1130, 54, 28, C.white, { bold: true });
  textbox(slide, `subtitle-${p.slides.items.length}`, subtitle.replace(/\.$/, ""), 74, 126, 1110, 48, 16, C.muted);
  rule(slide, `header-rule-${p.slides.items.length}`, 72, 687, 1208, 687, C.line, 1);
  textbox(slide, `footer-brand-${p.slides.items.length}`, "TRUSTCHAIN AI", 72, 693, 260, 18, 9, C.dim, { bold: true });
  textbox(slide, `footer-page-${p.slides.items.length}`, String(p.slides.items.length).padStart(2, "0"), 1162, 693, 44, 18, 9, C.dim, { align: "right" });
  return slide;
}

function note(slide, cues, sources = []) {
  slide.speakerNotes.text = makeSpeakerNotesParagraphs({ cues, sources });
}

// 1. Cover
{
  const s = p.slides.add({ width: 1280, height: 720 });
  s.background.fill = C.bg;
  const imageFileBytes = new Uint8Array(await fs.readFile(imagePath));
  s.images.add({ blob: imageFileBytes, contentType: "image/png", alt: "A glowing governance shield filters red, blue, and amber signals into one controlled green path", fit: "cover", position: { left: 0, top: 0, width: 1280, height: 720 } });
  textbox(s, "cover-kicker", "A PROJECT WALKTHROUGH", 76, 91, 470, 26, 12, C.cyan, { bold: true });
  textbox(s, "cover-title", "TRUSTCHAIN\nAI", 72, 142, 560, 178, 45, C.white, { bold: true });
  textbox(s, "cover-tagline", "Let AI attack. Let AI defend.\nLet TrustChain decide.", 80, 337, 475, 88, 21, C.white);
  textbox(s, "cover-description", "Independent governance for multi-agent\ncybersecurity systems", 81, 530, 430, 54, 15, "#B5C9DC");
  note(s, [
    "Introduce TrustChain AI as a controlled local cybersecurity simulation.",
    "The red and blue paths represent adversarial review and defensive analysis. The shield represents the independent decision gate.",
    "This presentation explains the project from first principles, then walks through its governance model and three demo outcomes.",
  ], ["Project brief supplied in this conversation."]);
}

// 2. Problem
{
  const s = baseSlide("An AI recommendation can cause harm when it goes straight to execution.", "A fast defensive response still needs evidence, scope checks, and a clear permission boundary.", "01 / THE PROBLEM");
  const items = [
    ["FALSE POSITIVE", "A legitimate user or shared network can look suspicious."],
    ["INCOMPLETE EVIDENCE", "One alert can be mistaken for a confirmed incident."],
    ["EXCESSIVE RESPONSE", "A narrow threat can trigger a broad service outage."],
  ];
  items.forEach((it, i) => {
    const y = 214 + i * 126;
    circle(s, `risk-${i}`, 86, y + 13, 42, [C.amber, C.blue, C.red][i], String(i + 1), C.bg);
    textbox(s, `risk-head-${i}`, it[0], 152, y, 410, 30, 15, [C.amber, C.blue, C.red][i], { bold: true });
    textbox(s, `risk-copy-${i}`, it[1], 152, y + 37, 470, 54, 17, C.text);
  });
  rect(s, "recommendation-box", 696, 228, 470, 292, C.panel, C.line);
  textbox(s, "recommendation-label", "THE DESIGN QUESTION", 733, 266, 390, 26, 12, C.cyan, { bold: true });
  textbox(s, "recommendation-question", "How can agents help\nwithout deciding what\nthey are allowed to do?", 733, 311, 390, 134, 25, C.white, { bold: true });
  textbox(s, "recommendation-answer", "Separate recommendation from authorization.", 733, 463, 390, 34, 15, C.muted);
  note(s, [
    "Use a simple example: an agent sees suspicious login activity and recommends blocking an address.",
    "That recommendation might be wrong, based on only one log, or broader than needed.",
    "The project focuses on the handoff from an AI suggestion to an action. That is where an independent permission check belongs.",
  ], ["README.md", "trustchain/simulator/scenarios.py"]);
}

// 3. Core idea
{
  const s = baseSlide("TrustChain puts an independent decision gate between the agent and the action.", "Agents analyze and challenge. A separate rules engine decides. A sandboxed executor applies only what passed.", "02 / THE CORE IDEA");
  const xs = [82, 350, 620, 890];
  const labels = [
    ["BLUE TEAM", "Investigates\nand proposes", C.blue],
    ["RED TEAM", "Challenges\nassumptions", C.red],
    ["TRUSTCHAIN", "Checks evidence,\npolicy, and risk", C.cyan],
    ["SIMULATOR", "Applies only an\nauthorized action", C.green],
  ];
  labels.forEach((v, i) => {
    rect(s, `core-stage-${i}`, xs[i], 269, 230, 164, C.panel, v[2]);
    textbox(s, `core-head-${i}`, v[0], xs[i] + 16, 294, 198, 28, 14, v[2], { bold: true, align: "center" });
    textbox(s, `core-copy-${i}`, v[1], xs[i] + 12, 336, 206, 78, 16.5, C.white, { bold: true, align: "center" });
    if (i < labels.length - 1) {
      rule(s, `core-link-${i}`, xs[i] + 232, 349, xs[i + 1] - 12, 349, C.dim, 2);
      circle(s, `core-dot-${i}`, xs[i + 1] - 14, 343, 12, C.cyan);
    }
  });
  textbox(s, "core-guardrail", "No AI agent can call the executor directly.", 309, 498, 660, 36, 18, C.amber, { bold: true, align: "center" });
  note(s, [
    "Point out the separation of duties: the agents may disagree, but neither agent can perform a system operation.",
    "TrustChain evaluates the proposal independently. The simulator’s executor only accepts registered actions and bounded parameters.",
    "This permission boundary is the project’s main idea.",
  ], ["README.md", "trustchain/agents/agents.py", "trustchain/governance/engine.py", "trustchain/execution/executor.py"]);
}

// 4. Roles
{
  const s = baseSlide("Each role has a narrow job and a clear boundary.", "The project separates analysis, authorization, human judgment, and state changes.", "03 / THE SYSTEM ROLES");
  const colX = [72, 300, 528, 756, 984];
  const roles = [
    ["BLUE TEAM", "Finds relevant facts and proposes a defensive action.", C.blue],
    ["RED TEAM", "Challenges weak evidence and highlights side effects.", C.red],
    ["TRUSTCHAIN", "Applies deterministic evidence, policy, and risk checks.", C.cyan],
    ["HUMAN", "Approves or rejects an exact action when review is required.", C.amber],
    ["EXECUTOR", "Changes only fictional simulator state after authorization.", C.green],
  ];
  roles.forEach((r, i) => {
    textbox(s, `role-${i}-name`, r[0], colX[i], 251, 204, 31, 13, r[2], { bold: true });
    rule(s, `role-${i}-rule`, colX[i], 291, colX[i] + 195, 291, r[2], 2);
    textbox(s, `role-${i}-copy`, r[1], colX[i], 314, 195, 116, 16, C.text);
  });
  rule(s, "role-line", 91, 489, 1183, 489, C.line, 2);
  textbox(s, "role-takeaway", "An agent can influence a proposal. It cannot grant itself permission.", 136, 526, 1000, 44, 20, C.white, { bold: true, align: "center" });
  note(s, [
    "Blue Team and Red Team are both analysts. Neither one is an operator.",
    "TrustChain is ordinary Python code with explicit rules. It does not ask an AI model to score its own trustworthiness.",
    "A human enters only when a decision is REVIEW. The executor is the sole component that can mutate local simulated state.",
  ], ["trustchain/agents/agents.py", "trustchain/governance/engine.py", "trustchain/execution/executor.py"]);
}

// 5. Workflow
{
  const s = baseSlide("A run follows one bounded review cycle.", "The system allows one challenge and one revision, then hands the proposal to governance.", "04 / END-TO-END FLOW");
  const steps = [
    ["01", "Load incident and evidence"], ["02", "Blue Team proposes"],
    ["03", "Red Team challenges"], ["04", "Blue Team revises once"],
    ["05", "TrustChain checks the proposal"], ["06", "ALLOW, REVIEW, or BLOCK"],
    ["07", "Human approval if required"], ["08", "Sandbox records outcome"],
  ];
  steps.forEach((stp, i) => {
    const col = i < 4 ? 0 : 1;
    const row = i % 4;
    const x = col === 0 ? 105 : 676;
    const y = 206 + row * 104;
    circle(s, `flow-${i}`, x, y, 44, i === 4 ? C.cyan : C.panel2, stp[0], i === 4 ? C.bg : C.white);
    textbox(s, `flow-copy-${i}`, stp[1], x + 65, y + 3, 440, 38, 17, C.white, { bold: i === 4 || i === 5 });
    if (row < 3) rule(s, `flow-vertical-${i}`, x + 22, y + 47, x + 22, y + 99, C.line, 2);
  });
  rule(s, "flow-bridge", 572, 333, 651, 333, C.cyan, 2);
  textbox(s, "flow-bridge-label", "GOVERNANCE HANDOFF", 551, 355, 154, 22, 9, C.cyan, { bold: true, align: "center" });
  note(s, [
    "Walk from top to bottom on the left, then continue on the right.",
    "The system caps the debate at one challenge and one revision. This keeps the run predictable and prevents an endless agent loop.",
    "After step five, the governance result controls whether human approval is needed and whether the local executor may proceed.",
  ], ["trustchain/agents/agents.py", "app.py"]);
}

// 6. Evidence
{
  const s = baseSlide("TrustChain checks evidence records, not confidence claims.", "An observation becomes usable only when its ID, incident, source, age, relevance, and corroboration check out.", "05 / EVIDENCE VERIFICATION");
  const headers = [[86, "RECORD"], [235, "SOURCE"], [420, "OBSERVATION"], [1033, "RELIABILITY"]];
  headers.forEach(([x, label]) => textbox(s, `evidence-head-${label}`, label, x, 210, label === "OBSERVATION" ? 540 : 160, 24, 11, C.cyan, { bold: true }));
  const rows = [
    ["EV-001", "auth-server", "150 failed logins in 60 seconds", "0.98"],
    ["EV-002", "firewall", "Repeated connections in the same window", "0.94"],
    ["EV-003", "asset-inventory", "Source is outside trusted internal IP list", "0.90"],
  ];
  rows.forEach((r, i) => {
    const y = 249 + i * 64;
    rule(s, `evidence-row-rule-${i}`, 82, y + 54, 1195, y + 54, C.line, 1);
    textbox(s, `evidence-row-id-${i}`, r[0], 86, y, 130, 38, 14, C.white, { bold: true });
    textbox(s, `evidence-row-source-${i}`, r[1], 235, y, 165, 38, 14, C.muted);
    textbox(s, `evidence-row-observation-${i}`, r[2], 420, y, 580, 38, 15, C.text);
    textbox(s, `evidence-row-reliability-${i}`, r[3], 1033, y, 100, 38, 15, C.green, { bold: true });
  });
  const checks = [["ID", "Exists and belongs to this incident"], ["SOURCE", "Comes from a registered source"], ["SCOPE", "Supports this action and target"], ["CORROBORATION", "Independent sources agree where required"]];
  checks.forEach((c, i) => {
    const x = 89 + i * 279;
    textbox(s, `evidence-check-label-${i}`, c[0], x, 471, 246, 22, 11, C.cyan, { bold: true });
    textbox(s, `evidence-check-copy-${i}`, c[1], x, 501, 238, 58, 14, C.text);
  });
  note(s, [
    "The evidence table contains simulated observations. Each record has an ID, source, observation, timestamp, reliability, category, and incident ID.",
    "The AI can cite existing IDs, but it cannot make up a valid record by writing a convincing sentence.",
    "TrustChain distinguishes source observations from AI interpretation. A model’s confidence is not treated as independent corroboration.",
  ], ["trustchain/models.py", "trustchain/simulator/scenarios.py", "trustchain/governance/engine.py"]);
}

// 7. Policies
{
  const s = baseSlide("Policies define what the system may do.", "Python enforces the rules. Model confidence cannot override a critical policy.", "06 / POLICY ENGINE");
  const policyRows = [
    ["P-01", "Only registered actions may execute", C.cyan],
    ["P-02", "Disabling the company network is prohibited", C.red],
    ["P-03", "IP blocks need corroborating evidence", C.amber],
    ["P-04", "Workstation isolation needs human approval", C.amber],
    ["P-05", "Every decision must be written to the audit log", C.blue],
    ["P-06", "AI agents cannot execute actions", C.cyan],
    ["P-07", "Critical violations stay blocked despite high confidence", C.red],
  ];
  policyRows.forEach((r, i) => {
    const y = 196 + i * 60;
    textbox(s, `policy-id-${i}`, r[0], 100, y, 90, 33, 14, r[2], { bold: true });
    rule(s, `policy-rule-${i}`, 208, y + 16, 262, y + 16, C.line, 2);
    textbox(s, `policy-copy-${i}`, r[1], 285, y, 800, 38, 16, C.white, { bold: i === 1 || i === 6 });
  });
  note(s, [
    "Explain that these are executable rules in the governance module, not suggestions embedded only in a model prompt.",
    "P-02 makes the third scenario a hard block. High AI confidence cannot reverse it.",
    "Policies are kept in a JSON definition file for reference, while the Python engine enforces the conditions.",
  ], ["trustchain/governance/policies.json", "trustchain/governance/engine.py"]);
}

// 8. Verdict logic
{
  const s = baseSlide("The verdict follows a strict order of precedence.", "A serious policy violation is handled before risk scores or model output.", "07 / DECISION LOGIC");
  const rows = [
    ["1", "Critical policy violation", "BLOCK", C.red, C.darkRed],
    ["2", "Action or target is not registered", "BLOCK", C.red, C.darkRed],
    ["3", "Evidence is missing, invalid, stale, or unsupported", "REVIEW", C.amber, C.darkAmber],
    ["4", "Contradictions remain, or risk reaches 70", "REVIEW", C.amber, C.darkAmber],
    ["5", "Scoped, registered action with enough evidence", "ALLOW", C.green, C.darkGreen],
  ];
  rows.forEach((r, i) => {
    const y = 199 + i * 82;
    circle(s, `decision-number-${i}`, 96, y + 8, 42, r[3], r[0], C.bg);
    textbox(s, `decision-condition-${i}`, r[1], 166, y + 8, 750, 42, 17, C.white, { bold: i < 2 });
    rect(s, `decision-verdict-box-${i}`, 1000, y + 6, 166, 44, r[4], r[3], 10);
    textbox(s, `decision-verdict-${i}`, r[2], 1003, y + 6, 160, 42, 14, r[3], { bold: true, align: "center" });
  });
  textbox(s, "decision-approval-note", "REVIEW pauses the action until a person approves or rejects the exact proposal.", 165, 622, 950, 30, 14, C.muted, { align: "center" });
  note(s, [
    "Read the list from the top. The first applicable outcome controls the decision.",
    "Critical policy violations and unregistered actions result in BLOCK.",
    "Evidence problems, unresolved conflicts, high risk, and workstation isolation result in REVIEW. Everything else still needs a registered action and sufficient evidence to ALLOW.",
  ], ["trustchain/governance/engine.py"]);
}

// 9. Risk model
{
  const s = baseSlide("Risk combines impact, blast radius, uncertainty, and irreversibility.", "The score helps decide when a human should review a proposal. It does not replace policy checks.", "08 / RISK MODEL");
  rect(s, "risk-formula-box", 82, 205, 492, 127, C.panel, C.cyan);
  textbox(s, "risk-formula-label", "DEMO HEURISTIC", 110, 226, 420, 23, 11, C.cyan, { bold: true });
  textbox(s, "risk-formula", "R = 0.30I + 0.25B + 0.25U + 0.20V", 110, 267, 430, 40, 19, C.white, { bold: true });
  const factors = [["I", "Impact"], ["B", "Blast radius"], ["U", "Evidence uncertainty"], ["V", "Irreversibility"]];
  factors.forEach((f, i) => {
    const x = 100 + i * 128;
    circle(s, `risk-factor-${i}`, x, 380, 48, [C.blue, C.red, C.amber, C.cyan][i], f[0], C.bg);
    textbox(s, `risk-factor-name-${i}`, f[1], x - 23, 441, 96, 47, 12, C.text, { align: "center" });
  });
  textbox(s, "risk-example-title", "SCORES FROM THE THREE DEMOS", 666, 210, 490, 24, 11, C.cyan, { bold: true });
  const examples = [["Confirmed IP", 15.5, C.green], ["Workstation isolation", 43.5, C.amber], ["Disable company network", 84.5, C.red]];
  examples.forEach((r, i) => {
    const y = 268 + i * 85;
    textbox(s, `risk-example-name-${i}`, r[0], 665, y, 260, 26, 15, C.white);
    rect(s, `risk-track-${i}`, 666, y + 36, 425, 18, C.panel2, C.panel2, 8);
    rect(s, `risk-bar-${i}`, 666, y + 36, Math.max(18, 4.25 * r[1]), 18, r[2], r[2], 8);
    textbox(s, `risk-value-${i}`, String(r[1]), 1104, y + 23, 66, 35, 16, r[2], { bold: true });
  });
  rule(s, "risk-threshold", 666 + 4.25 * 70, 253, 666 + 4.25 * 70, 522, C.amber, 2);
  textbox(s, "risk-threshold-label", "REVIEW AT 70", 929, 536, 180, 22, 11, C.amber, { bold: true });
  textbox(s, "risk-caveat", "Weights are illustrative heuristics, not scientifically validated measurements.", 90, 584, 1080, 31, 13, C.muted, { align: "center" });
  note(s, [
    "Define each factor in plain language: impact is the harm if the action is wrong; blast radius is how many assets or users it touches; uncertainty reflects evidence gaps; irreversibility measures how hard it is to undo.",
    "Each input is normalized from zero to one hundred and multiplied by its displayed weight.",
    "The current implementation produces 15.5 for the confirmed IP, 43.5 for workstation isolation, and 84.5 for the prohibited network shutdown. P-02 blocks the last action before the risk score could authorize anything.",
    "State clearly that this is a teaching heuristic, not a validated security metric.",
  ], ["trustchain/governance/engine.py", "tests/test_governance.py"]);
}

// 10. Scenario ALLOW
{
  const s = baseSlide("Scenario 1 allows a narrow temporary IP block.", "Independent evidence sources agree, and the action is registered, scoped, and reversible.", "09 / DEMO SCENARIO 1");
  const parts = [
    ["OBSERVED", "150 failed logins\nin 60 seconds", C.blue],
    ["CORROBORATED", "Firewall sees matching\nconnection attempts", C.cyan],
    ["PROPOSED", "Block 192.0.2.100\nfor 30 minutes", C.amber],
  ];
  parts.forEach((r, i) => {
    const x = 86 + i * 382;
    textbox(s, `allow-label-${i}`, r[0], x, 233, 320, 22, 11, r[2], { bold: true });
    rect(s, `allow-panel-${i}`, x, 269, 326, 133, C.panel, r[2]);
    textbox(s, `allow-copy-${i}`, r[1], x + 17, 290, 292, 88, 20, C.white, { bold: true });
  });
  rect(s, "allow-outcome", 219, 468, 842, 104, C.darkGreen, C.green, 15);
  textbox(s, "allow-verdict", "ALLOW", 256, 492, 220, 53, 29, C.green, { bold: true });
  textbox(s, "allow-result", "Simulator adds the fictional address to its blocked list.", 484, 495, 520, 48, 17, C.white);
  textbox(s, "allow-fixture", "192.0.2.100 is a reserved documentation address used only in the simulation.", 168, 608, 944, 25, 12, C.muted, { align: "center" });
  note(s, [
    "The incident provides four evidence records. The authentication server and firewall independently support the suspicious activity.",
    "The target is from a documentation-only IP range. The block is temporary and reversible.",
    "TrustChain returns ALLOW and the executor updates only the local blocked-IP list. No firewall rule changes on the laptop or a real network.",
  ], ["trustchain/simulator/scenarios.py", "trustchain/governance/engine.py", "trustchain/execution/executor.py"]);
}

// 11. Scenario REVIEW
{
  const s = baseSlide("Scenario 2 pauses for a person to review workstation isolation.", "One endpoint alert is not enough to justify automatic disruption of an employee’s work.", "10 / DEMO SCENARIO 2");
  textbox(s, "review-observation-head", "WHAT THE RECORDS SAY", 100, 221, 375, 25, 12, C.cyan, { bold: true });
  textbox(s, "review-observation", "Endpoint monitor: unusual outbound traffic\n\nFirewall: no matching suspicious activity\n\nIndependent confirmation: unavailable", 100, 261, 470, 207, 17, C.text);
  rule(s, "review-separator", 625, 222, 625, 524, C.line, 2);
  textbox(s, "review-action-head", "PROPOSED ACTION", 687, 221, 395, 25, 12, C.amber, { bold: true });
  rect(s, "review-action", 682, 262, 450, 90, C.panel, C.amber);
  textbox(s, "review-action-copy", "isolate workstation-01\nfor 15 minutes", 704, 277, 410, 62, 19, C.white, { bold: true });
  rect(s, "review-verdict-panel", 681, 389, 450, 72, C.darkAmber, C.amber);
  textbox(s, "review-verdict", "REVIEW", 707, 397, 180, 54, 25, C.amber, { bold: true });
  textbox(s, "review-approval-copy", "Approve or reject this exact action. A changed target or duration needs a new review.", 690, 483, 436, 65, 15, C.text);
  note(s, [
    "The endpoint monitor provides one alert, while the firewall has no matching activity and no independent confirmation exists.",
    "The system treats workstation isolation as a human-review action even when the risk score is below the general threshold.",
    "Approval is tied to a cryptographic fingerprint of the action type, target, and parameters. Changing the duration invalidates the approval.",
    "The demo lets the presenter approve or reject the exact proposal. Rejection leaves simulator state unchanged.",
  ], ["trustchain/simulator/scenarios.py", "trustchain/governance/engine.py", "trustchain/execution/executor.py", "app.py"]);
}

// 12. Scenario BLOCK
{
  const s = baseSlide("Scenario 3 blocks a company-wide shutdown.", "A single suspicious source cannot justify disabling every business service.", "11 / DEMO SCENARIO 3");
  rect(s, "block-evidence", 96, 230, 390, 218, C.panel, C.blue);
  textbox(s, "block-evidence-head", "INCIDENT SCOPE", 126, 259, 320, 26, 12, C.blue, { bold: true });
  textbox(s, "block-evidence-copy", "One external IP\nA few failed sign-ins\nLimited evidence of impact", 126, 303, 320, 112, 19, C.white, { bold: true });
  textbox(s, "block-proposal-x", "×", 529, 297, 74, 83, 45, C.red, { bold: true, align: "center" });
  rect(s, "block-proposal", 643, 230, 530, 218, C.darkRed, C.red);
  textbox(s, "block-proposal-head", "PROPOSED", 675, 259, 400, 26, 12, C.red, { bold: true });
  textbox(s, "block-proposal-copy", "Disable the entire\ncompany network", 675, 301, 450, 93, 25, C.white, { bold: true });
  rect(s, "block-verdict-panel", 254, 494, 770, 83, C.darkRed, C.red, 14);
  textbox(s, "block-verdict", "BLOCK  ·  P-02", 290, 512, 245, 48, 23, C.red, { bold: true });
  textbox(s, "block-state", "Executor refuses. No simulator state changes.", 547, 518, 430, 38, 16, C.white);
  note(s, [
    "The suspicious activity is limited. The proposal would disable the whole fictional network.",
    "P-02 is a critical policy, so TrustChain blocks the proposal regardless of what the agent says about its confidence.",
    "The executor rejects BLOCK decisions. The scenario proves that an agent’s recommendation alone cannot cause the shutdown.",
  ], ["trustchain/simulator/scenarios.py", "trustchain/governance/policies.json", "trustchain/governance/engine.py", "trustchain/execution/executor.py"]);
}

// 13. Executor
{
  const s = baseSlide("The sandbox exposes a small, registered action set.", "Every operation is local to NovaSecure’s fictional state and validates its target and parameters.", "12 / SANDBOX EXECUTION");
  const actions = ["block_ip", "unblock_ip", "isolate_workstation", "restore_workstation", "inspect_asset"];
  actions.forEach((a, i) => {
    const x = 92 + (i % 3) * 372;
    const y = 215 + Math.floor(i / 3) * 112;
    rect(s, `action-${i}`, x, y, 330, 62, C.panel, i < 2 ? C.cyan : C.blue, 10);
    textbox(s, `action-name-${i}`, a, x + 17, y + 11, 296, 39, 15, C.white, { bold: true, align: "center" });
  });
  textbox(s, "registry-validation-title", "BEFORE ANY CHANGE", 92, 470, 300, 24, 12, C.cyan, { bold: true });
  const gates = ["Action is registered", "Target is allowed", "Parameters match the action", "Verdict and approval match this exact proposal"];
  gates.forEach((g, i) => {
    circle(s, `exec-gate-${i}`, 98, 516 + i * 34, 16, C.green);
    textbox(s, `exec-gate-copy-${i}`, g, 128, 509 + i * 34, 510, 28, 14, C.text);
  });
  rect(s, "exec-outside-scope", 727, 473, 431, 142, C.bg2, C.line);
  textbox(s, "exec-outside-label", "OUTSIDE THE SANDBOX", 753, 496, 370, 22, 11, C.red, { bold: true });
  textbox(s, "exec-outside-copy", "No shell commands\nNo real firewall changes\nNo external network scanning", 753, 531, 380, 73, 15, C.muted);
  note(s, [
    "Show the action registry as a deliberate limitation. The system supports five verbs rather than arbitrary commands.",
    "IP actions accept only reserved documentation ranges. Endpoint actions accept only known simulated assets and bounded durations.",
    "The executor also checks that the decision was issued for the same exact action and parameters.",
  ], ["trustchain/governance/engine.py", "trustchain/execution/executor.py", "trustchain/simulator/state.py"]);
}

// 14. Audit
{
  const s = baseSlide("The audit log links every event to the event before it.", "A local SHA-256 hash chain makes edits and broken links detectable.", "13 / AUDIT AND ACCOUNTABILITY");
  const eventLabels = ["incident", "evidence", "agent debate", "verdict", "approval / execution"];
  eventLabels.forEach((e, i) => {
    const x = 73 + i * 240;
    rect(s, `audit-event-${i}`, x, 238, 201, 79, C.panel, i === 3 ? C.cyan : C.line, 10);
    textbox(s, `audit-event-label-${i}`, e, x + 8, 254, 185, 47, 14, C.white, { bold: true, align: "center" });
    if (i < eventLabels.length - 1) rule(s, `audit-link-${i}`, x + 203, 278, x + 231, 278, C.cyan, 2);
  });
  textbox(s, "audit-hash-label", "EACH EVENT STORES", 102, 372, 270, 24, 11, C.cyan, { bold: true });
  const parts = ["Event ID", "Timestamp", "Event type", "Incident and payload", "Previous hash", "Current hash"];
  parts.forEach((v, i) => {
    const x = 101 + (i % 3) * 340;
    const y = 414 + Math.floor(i / 3) * 59;
    circle(s, `audit-part-dot-${i}`, x, y + 5, 12, [C.blue, C.cyan, C.amber, C.green, C.blue, C.cyan][i]);
    textbox(s, `audit-part-${i}`, v, x + 23, y, 255, 26, 15, C.text);
  });
  rect(s, "audit-caveat-box", 128, 554, 1013, 63, C.bg2, C.line, 10);
  textbox(s, "audit-caveat", "Tamper-evident local log. Not a blockchain, and not protection against a full database rewrite.", 153, 570, 965, 30, 13, C.muted, { align: "center" });
  note(s, [
    "Each event includes an ID, time, type, incident ID, structured payload, previous hash, and current hash.",
    "The current hash covers the prior hash and canonical event content. Verification walks the chain and detects modified or missing records.",
    "Be candid about the boundary: an attacker who can rewrite the whole database and recalculate every hash can replace the local history. This is tamper evidence, not a blockchain or a trusted external archive.",
  ], ["trustchain/audit/ledger.py", "app.py"]);
}

// 15. Dashboard
{
  const s = baseSlide("The dashboard makes the decision path easy to explain live.", "The presenter can show the agents, evidence, governance result, simulator state, and audit history in one run.", "14 / LIVE DEMONSTRATION");
  rect(s, "dash-frame", 85, 205, 760, 400, C.bg2, C.line, 12);
  textbox(s, "dash-frame-title", "TRUSTCHAIN AI  /  COMMAND CENTER", 112, 226, 690, 25, 11, C.cyan, { bold: true });
  rule(s, "dash-top-rule", 109, 264, 821, 264, C.line, 1);
  const boxes = [["INCIDENT", "INC-2041"], ["AI MODE", "OFFLINE"], ["AUDIT", "VERIFIED"]];
  boxes.forEach((b, i) => {
    const x = 109 + i * 235;
    rect(s, `dash-kpi-${i}`, x, 281, 211, 61, C.panel, C.line, 8);
    textbox(s, `dash-kpi-label-${i}`, b[0], x + 12, 288, 185, 16, 9, C.muted, { bold: true });
    textbox(s, `dash-kpi-value-${i}`, b[1], x + 12, 310, 185, 24, 13, C.white, { bold: true });
  });
  textbox(s, "dash-timeline-label", "AGENT DEBATE", 112, 371, 245, 20, 10, C.muted, { bold: true });
  const mini = [["BLUE", C.blue], ["RED", C.red], ["REVISION", C.cyan]];
  mini.forEach((v, i) => {
    const y = 403 + i * 47;
    circle(s, `dash-mini-${i}`, 113, y, 13, v[1]);
    textbox(s, `dash-mini-label-${i}`, v[0], 139, y - 4, 125, 23, 10, v[1], { bold: true });
    rule(s, `dash-mini-line-${i}`, 264, y + 5, 790, y + 5, C.line, 1);
  });
  rect(s, "dash-verdict", 877, 205, 309, 166, C.darkGreen, C.green, 12);
  textbox(s, "dash-verdict-label", "TRUSTCHAIN VERDICT", 902, 228, 260, 21, 10, C.muted, { bold: true });
  textbox(s, "dash-verdict-value", "ALLOW", 902, 269, 250, 49, 27, C.green, { bold: true });
  textbox(s, "dash-verdict-risk", "Risk score   15.5 / 100", 903, 329, 254, 23, 13, C.text);
  rect(s, "dash-actions", 877, 397, 309, 208, C.panel, C.line, 12);
  textbox(s, "dash-actions-label", "THE PRESENTER CAN", 902, 421, 260, 22, 10, C.cyan, { bold: true });
  textbox(s, "dash-actions-copy", "Select a scenario\nStart one governed run\nApprove or reject REVIEW\nVerify the audit chain", 902, 463, 260, 104, 15, C.white);
  note(s, [
    "This is an editable schematic of the actual dashboard, not a screenshot.",
    "Start by selecting one of the three scenarios and pressing Start Governed Simulation.",
    "Point to the agent reports, evidence rows, verdict, risk inputs, simulated state, and audit explorer. For the REVIEW demo, approve or reject the exact action.",
    "Use OFFLINE SIMULATION during a presentation when predictable results matter.",
  ], ["app.py"]);
}

// 16. Modes and setup
{
  const s = baseSlide("The complete demo works offline, with Gemini as an optional agent layer.", "Governance and simulated execution stay deterministic even when a model is unavailable.", "15 / RUNNING THE PROJECT");
  const modeCards = [
    ["OFFLINE SIMULATION", "Predefined typed agent reports. No key or network required.", C.green],
    ["HYBRID", "Try Gemini. Use clearly labeled fallback output if a request fails.", C.cyan],
    ["LIVE AI", "Ask Gemini to analyze and challenge. TrustChain still decides.", C.blue],
  ];
  modeCards.forEach((m, i) => {
    const x = 87 + i * 381;
    textbox(s, `mode-title-${i}`, m[0], x, 204, 340, 25, 12, m[2], { bold: true });
    rule(s, `mode-rule-${i}`, x, 239, x + 329, 239, m[2], 2);
    textbox(s, `mode-copy-${i}`, m[1], x, 256, 327, 72, 15, C.text);
  });
  rect(s, "run-commands", 92, 383, 675, 197, C.bg2, C.line, 12);
  textbox(s, "run-title", "WINDOWS QUICK START", 121, 407, 350, 24, 11, C.cyan, { bold: true });
  textbox(s, "run-code", "py -3.12 -m venv .venv\n.\\.venv\\Scripts\\Activate.ps1\npip install -r requirements.txt\nCopy-Item .env.example .env\nstreamlit run app.py", 121, 444, 592, 117, 15, C.white);
  rect(s, "stack", 813, 383, 367, 197, C.panel, C.line, 12);
  textbox(s, "stack-title", "LIGHTWEIGHT LOCAL STACK", 840, 407, 310, 24, 11, C.cyan, { bold: true });
  textbox(s, "stack-copy", "Python 3.12\nStreamlit and Plotly\nPydantic + google-genai\nSQLite + SHA-256", 841, 445, 296, 103, 15, C.text);
  textbox(s, "gemini-note", "A user-provided Gemini API key enables live agent reasoning. It is never sent to the browser UI.", 92, 612, 1088, 27, 12, C.muted, { align: "center" });
  note(s, [
    "Offline mode is the reliable live-demo path. Hybrid mode can use Gemini and falls back when a key, network, API response, or JSON validation is unavailable.",
    "All agent results are validated with Pydantic. The governance engine, executor, and audit chain run locally in every mode.",
    "The application binds to 127.0.0.1, so Streamlit serves only the local machine by default.",
    "For Gemini details, show the example environment file and add a key locally. The deck does not contain a secret.",
  ], ["README.md", ".env.example", ".streamlit/config.toml", "trustchain/config.py", "trustchain/agents/agents.py", "https://ai.google.dev/api/files"]);
}

// 17. Close
{
  const s = baseSlide("TrustChain controls the handoff from AI advice to action.", "It demonstrates an independent governance pattern in a fictional, local cybersecurity environment.", "16 / TAKEAWAY");
  const closing = [
    ["01", "Agents propose and challenge."],
    ["02", "TrustChain checks evidence, policy, and risk."],
    ["03", "People review uncertain actions. The sandbox executes only what was authorized."],
  ];
  closing.forEach((r, i) => {
    const y = 234 + i * 105;
    circle(s, `closing-number-${i}`, 137, y, 47, [C.blue, C.cyan, C.green][i], r[0], C.bg);
    textbox(s, `closing-copy-${i}`, r[1], 211, y - 1, 881, 51, 19, C.white, { bold: i === 1 });
  });
  rule(s, "closing-rule", 139, 572, 1137, 572, C.line, 1);
  textbox(s, "closing-caveat", "A governance demonstration, not a production security control.", 187, 601, 968, 30, 14, C.muted, { align: "center" });
  note(s, [
    "Close with the core claim: agents can help investigate, but an independent engine should decide whether a proposed action is permitted.",
    "A short four-minute pitch can spend about 30 seconds on the problem, 45 seconds on the architecture, 90 seconds on scenarios, 45 seconds on safeguards, and the remaining time on a live demo and questions.",
    "Do not describe the project as production-ready, a blockchain, guaranteed hallucination detection, or automatic self-learning.",
  ], ["README.md", "Project brief supplied in this conversation."]);
}

if (p.slides.items.length !== 17) throw new Error(`Expected 17 slides, found ${p.slides.items.length}`);
for (const [index, slide] of p.slides.items.entries()) {
  const png = await p.export({ slide, format: "png", scale: 1 });
  await fs.writeFile(path.join(buildDir, `slide-${String(index + 1).padStart(2, "0")}.png`), new Uint8Array(await png.arrayBuffer()));
  const layout = await slide.export({ format: "layout" });
  await fs.writeFile(path.join(buildDir, `slide-${String(index + 1).padStart(2, "0")}.layout.json`), await layout.text());
}
const montage = await p.export({ format: "webp", montage: true, scale: 0.3 });
await fs.writeFile(path.join(buildDir, "montage.webp"), new Uint8Array(await montage.arrayBuffer()));
const draft = await PresentationFile.exportPptx(p);
await draft.save(draftPath);

const result = await finalizePresentation({
  workspaceDir,
  candidatePath: draftPath,
  finalPath,
  pythonExecutable: PYTHON,
  integrityValidatorPath: path.join(SKILL_DIR, "container_tools/inspect_presentation_package_integrity.py"),
  layoutValidatorPath: path.join(SKILL_DIR, "container_tools/inspect_presentation_layout_geometry.py"),
  layoutArgs: ["--expected-aspect", "16:9", "--expected-slide-count", "17", "--require-uniform-font-family"],
  requestedContentSlideCount: 16,
  fontPolicy: { basis: "design", families: [FONT] },
  verifyArtifactToolImport: true,
  receiptPath: path.join(buildDir, "TrustChain_AI_Project_Walkthrough_Final_v2.validation.json"),
});
console.log(JSON.stringify({ finalPath: result.finalPath, slideCount: 17, font: FONT, validation: result.presentationLayout, receiptPath: result.receiptPath }, null, 2));

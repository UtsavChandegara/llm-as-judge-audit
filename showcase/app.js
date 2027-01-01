/* LLM-as-a-Judge Audit — Interactive Showcase Logic */

// ---------- Theme Toggle ----------
const themeToggle = document.getElementById("themeToggle");
const rootEl = document.documentElement;
const savedTheme = localStorage.getItem("judge-showcase-theme");
if (savedTheme === "light" || savedTheme === "dark") {
  rootEl.setAttribute("data-theme", savedTheme);
}

function syncThemeBtn() {
  const isDark = rootEl.getAttribute("data-theme") === "dark";
  themeToggle.querySelector(".theme-label").textContent = isDark ? "Light" : "Dark";
}
syncThemeBtn();

themeToggle.addEventListener("click", () => {
  const next = rootEl.getAttribute("data-theme") === "dark" ? "light" : "dark";
  rootEl.setAttribute("data-theme", next);
  localStorage.setItem("judge-showcase-theme", next);
  syncThemeBtn();
});

// ---------- Architecture Diagrams & Node Inspector ----------
const LAYER_COLORS = {
  data: "var(--c-data)",
  py: "var(--c-py)",
  rule: "var(--c-rule)",
  llm: "var(--c-llm)",
  human: "var(--c-human)",
  out: "var(--c-out)",
};

const LAYER_LABELS = {
  data: "JSONL / JSON Data",
  py: "Python Harness",
  rule: "Plain-Text Rulebook",
  llm: "Remote LLM (Neural Net)",
  human: "Human Grader",
  out: "Audit Output",
};

const ARCH_VIEWS = {
  pipeline: {
    viewBox: "0 0 980 390",
    defaultNode: "audit",
    nodes: [
      { id: "questions", x: 20, y: 120, w: 155, h: 66, layer: "data", title: "questions.jsonl", sub: "30 Python Qs", file: "data/questions.jsonl", io: "Static dataset -> id, topic, question, key_points", desc: "30 curated Python interview/semantics questions covering mutability, closures, GIL, MRO, asyncio, typing, and edge cases." },
      { id: "gen", x: 215, y: 120, w: 165, h: 66, layer: "py", title: "generate_answers.py", sub: "Day 1 CLI script", file: "scripts/generate_answers.py", io: "questions.jsonl -> answers.jsonl + pairs.jsonl", desc: "Calls two different models over HTTPS, saves flat answers.jsonl (question, model, answer), and randomly assigns slot A vs B so blind grading never leaks which model is which." },
      { id: "models", x: 215, y: 18, w: 165, h: 62, layer: "llm", title: "Model A & Model B", sub: "External LLM APIs", file: "src/providers.py", io: "Prompt -> Answer text + latency_ms", desc: "Two already-trained neural networks (e.g., gpt-4o-mini vs gpt-4o, or Gemini vs Llama). We do NOT train them—we only call their REST endpoints." },
      { id: "pairs", x: 420, y: 120, w: 145, h: 66, layer: "data", title: "pairs.jsonl", sub: "30 blind A/B pairs", file: "data/pairs.jsonl", io: "30 rows: question, answer_a, answer_b, labels", desc: "Stores the randomized pairwise comparison dataset used by both the blind human grader and every automated judge run." },
      { id: "rubric", x: 420, y: 295, w: 145, h: 64, layer: "rule", title: "rubric.md", sub: "Shared rulebook", file: "rubric.md", io: "Plain Markdown pasted into prompts", desc: "NOT code or weights—just one clear Markdown grading sheet (Correctness > Completeness > Clarity + Weak/OK/Strong examples) shared by you and the judge." },
      { id: "human_cli", x: 605, y: 20, w: 155, h: 64, layer: "human", title: "grade_human.py", sub: "Day 2 blind CLI", file: "scripts/grade_human.py", io: "pairs.jsonl -> human_grades.jsonl", desc: "Hides model names AND never displays judge verdicts so you grade all 30 pairs without confirmation bias. Saves incrementally so you can quit and resume." },
      { id: "audit", x: 605, y: 125, w: 155, h: 70, layer: "py", title: "run_audit.py", sub: "Day 2 & 3 harness", file: "scripts/run_audit.py", io: "pairs + human_grades -> summary.json", desc: "Runs baseline, position swap (B, A), 10 zero-info padded answers, self-preference judge, and Day 3 fix ablations. Computes X/30 agreement and Cohen's κ via src/metrics.py." },
      { id: "judge_llm", x: 605, y: 295, w: 155, h: 64, layer: "llm", title: "Judge Model(s)", sub: "temp=0 · JSON mode", file: "src/providers.py", io: "Rubric + A/B -> JSON verdict", desc: "Off-the-shelf LLM acting as referee. Stateless HTTP POST per pair: send prompt + rubric + answers, receive structured JSON scores, winner, and reason." },
      { id: "report", x: 805, y: 125, w: 155, h: 70, layer: "out", title: "report.md & README", sub: "build_report.py", file: "scripts/build_report.py", io: "summary.json -> tables + 2 flip examples", desc: "Formats agreement before/after, bias flip counts, 2 real examples of flipped verdicts, and the exact headline line inside README.md." },
    ],
    edges: [
      { from: "questions", to: "gen" },
      { from: "gen", to: "models", dashed: true, label: "POST", xShift: -26, labelDx: -28, labelDy: 0 },
      { from: "models", to: "gen", dashed: true, xShift: 26 },
      { from: "gen", to: "pairs" },
      { from: "pairs", to: "human_cli" },
      { from: "pairs", to: "audit" },
      { from: "rubric", to: "audit" },
      { from: "rubric", to: "judge_llm", dashed: true },
      { from: "human_cli", to: "audit", label: "gold labels", labelDx: 48, labelDy: 0 },
      { from: "audit", to: "judge_llm", dashed: true, label: "HTTP POST", xShift: -26, labelDx: -42, labelDy: 0 },
      { from: "judge_llm", to: "audit", dashed: true, label: "JSON", xShift: 26, labelDx: 28, labelDy: 0 },
      { from: "audit", to: "report" },
    ],
  },
  "single-call": {
    viewBox: "0 0 1120 260",
    defaultNode: "api",
    nodes: [
      { id: "prompt_builder", x: 16, y: 82, w: 192, h: 88, layer: "py", title: "build_judge_messages()", sub: "src/prompts.py", file: "src/prompts.py", io: "question + A + B + rubric -> (system, user)", desc: "Assembles a single plain-text prompt containing the system instructions, rubric.md, optional anti-length clause, Question, Answer A, Answer B, and strict JSON schema." },
      { id: "http_post", x: 320, y: 82, w: 170, h: 88, layer: "py", title: "call_llm()", sub: "urllib.request POST", file: "src/providers.py", io: "JSON payload (temp=0, json_mode=True)", desc: "Pure stdlib HTTPS request with exponential backoff retries on HTTP 429/5xx. Supports Gemini, OpenAI, Anthropic, Groq, OpenRouter, Ollama, and custom OpenAI-compat URLs." },
      { id: "api", x: 602, y: 74, w: 196, h: 104, layer: "llm", title: "Remote Transformer NN", sub: "Stateless inference", file: "External Provider API", io: "Tokens in -> Tokens out (no memory)", desc: "Every judge call starts completely fresh—no conversation history, no message bus, no fine-tuning. Temperature 0 makes verdicts as deterministic as the provider allows." },
      { id: "parser", x: 896, y: 82, w: 208, h: 88, layer: "out", title: "parse_judge_json()", sub: "src/io_utils.py", file: "src/io_utils.py", io: "Raw text -> validated verdict dict", desc: "Strips markdown code fences, extracts balanced JSON objects, normalizes winner to 'A'/'B'/'tie', clamps 1–5 scores, and triggers up to 2 retries if parsing fails." },
    ],
    edges: [
      { from: "prompt_builder", to: "http_post", label: "system + user", labelDy: -18 },
      { from: "http_post", to: "api", dashed: true, label: "HTTPS POST", labelDy: -18 },
      { from: "api", to: "parser", dashed: true, label: "raw text", labelDy: -18 },
    ],
  },
  fixes: {
    viewBox: "0 0 1100 310",
    defaultNode: "combine",
    nodes: [
      { id: "base", x: 18, y: 112, w: 165, h: 76, layer: "py", title: "Baseline Judge", sub: "Order (A, B) only", file: "scripts/run_audit.py", io: "Single order, default prompt -> X/30", desc: "Baseline measurement on all 30 pairs in their original blind order with no bias mitigation rules. Establishes starting agreement and Cohen's κ." },
      { id: "fix1", x: 235, y: 26, w: 198, h: 68, layer: "py", title: "Fix 1: Both Orders", sub: "(A, B) AND (B, A)", file: "src/metrics.py", io: "invert_winner() + combine_both_orders()", desc: "Swaps Answer B first and Answer A second, maps the verdict back to original frame, and requires agreement across both orders—otherwise forces a conservative 'tie'." },
      { id: "fix2", x: 235, y: 116, w: 198, h: 68, layer: "rule", title: "Fix 2: Anti-Length Prompt", sub: "Ignore filler & recaps", file: "src/prompts.py", io: "ANTI_LENGTH_USER_CLAUSE", desc: "Explicitly instructs the judge that response length does NOT signal quality and that concise accurate answers must beat longer padded ones." },
      { id: "fix3", x: 235, y: 206, w: 198, h: 68, layer: "llm", title: "Fix 3: Cross-Family Judge", sub: "is_cross_family()", file: "src/metrics.py", io: "judge_family != A/B families", desc: "Prevents self-preference by enforcing that the fixed judge belongs to a different model family than both answer models (e.g., Gemini judging OpenAI outputs)." },
      { id: "combine", x: 505, y: 104, w: 196, h: 92, layer: "py", title: "Ablation Matrix", sub: "Isolates each fix", file: "scripts/run_audit.py", io: "4 fixed variants vs baseline", desc: "Computes agreement for baseline, both-orders alone, anti-length alone, both+anti-length, and all 3 fixes together—so you can prove which fix helped most in interviews." },
      { id: "final", x: 874, y: 104, w: 208, h: 92, layer: "out", title: "summary.json & report.md", sub: "Z/30 + κ delta", file: "src/report.py", io: "Headline + table + 2 flip examples", desc: "Records exact before/after agreement, Cohen's κ, re-tested length bias delta, and extracts the 2 clearest flipped verdicts from the position-bias run." },
    ],
    edges: [
      { from: "base", to: "fix1", toYOffset: 0 },
      { from: "base", to: "fix2" },
      { from: "base", to: "fix3" },
      { from: "fix1", to: "combine", toYOffset: -24 },
      { from: "fix2", to: "combine", toYOffset: 0 },
      { from: "fix3", to: "combine", toYOffset: 24 },
      { from: "combine", to: "final", label: "compute_agreement()", labelDy: -18 },
    ],
  },
};

let currentArchTab = "pipeline";
let selectedNodeId = ARCH_VIEWS.pipeline.defaultNode;

function renderInspector(view, nodeId) {
  const node = view.nodes.find((n) => n.id === nodeId) || view.nodes[0];
  const colorClass = `tag-${node.layer}`;
  const el = document.getElementById("nodeInspector");
  el.innerHTML = `
    <div>
      <span class="mm-tag ${colorClass}">${LAYER_LABELS[node.layer]}</span>
      <h3>${node.title}</h3>
      <p>${node.desc}</p>
    </div>
    <div class="inspector-meta">
      <div class="meta-row"><span>Location</span><code>${node.file}</code></div>
      <div class="meta-row"><span>Data Contract</span><code>${node.io}</code></div>
    </div>
  `;
}

function edgeAnchor(fromNode, toNode) {
  const fcx = fromNode.x + fromNode.w / 2;
  const fcy = fromNode.y + fromNode.h / 2;
  const tcx = toNode.x + toNode.w / 2;
  const tcy = toNode.y + toNode.h / 2;
  const dx = tcx - fcx;
  const dy = tcy - fcy;

  if (Math.abs(dx) >= Math.abs(dy)) {
    const startX = dx >= 0 ? fromNode.x + fromNode.w : fromNode.x;
    const endX = dx >= 0 ? toNode.x : toNode.x + toNode.w;
    return [startX, fcy, endX, tcy];
  }
  const startY = dy >= 0 ? fromNode.y + fromNode.h : fromNode.y;
  const endY = dy >= 0 ? toNode.y : toNode.y + toNode.h;
  return [fcx, startY, tcx, endY];
}

function renderArch(tabKey) {
  const view = ARCH_VIEWS[tabKey];
  if (!view.nodes.some((n) => n.id === selectedNodeId)) {
    selectedNodeId = view.defaultNode;
  }
  const nodeMap = Object.fromEntries(view.nodes.map((n) => [n.id, n]));

  const edgesPaths = [];
  const edgesLabels = [];

  for (const e of view.edges) {
    const [x1, y1, x2, y2] = edgeAnchor(nodeMap[e.from], nodeMap[e.to]);
    const sx = x1 + (e.xShift || 0);
    const ex = x2 + (e.xShift || 0);
    const sy = y1 + (e.fromYOffset || 0);
    const ey = y2 + (e.toYOffset || 0);
    const mx = (sx + ex) / 2;
    const my = (sy + ey) / 2;
    const isActive = e.from === selectedNodeId || e.to === selectedNodeId;
    const d = `M ${sx} ${sy} L ${ex} ${ey}`;
    const cls = `arch-edge ${e.dashed ? "dashed" : ""} ${isActive ? "active-edge" : ""}`;
    edgesPaths.push(`<path class="${cls}" d="${d}" marker-end="url(#${isActive ? "arrowActive" : "arrow"})" />`);

    if (e.label) {
      const lx = mx + (e.labelDx || 0);
      const ly = my + (e.labelDy || 0);
      const padX = 7;
      const pillW = e.label.length * 6.2 + padX * 2;
      const pillH = 18;
      edgesLabels.push(`
        <g class="edge-label-group">
          <rect class="edge-label-bg" x="${lx - pillW / 2}" y="${ly - pillH / 2 - 2}" width="${pillW}" height="${pillH}" rx="4" />
          <text class="edge-label" x="${lx}" y="${ly + 1.5}" text-anchor="middle">${e.label}</text>
        </g>
      `);
    }
  }

  const edgesSvg = edgesPaths.join("");
  const labelsSvg = edgesLabels.join("");

  const nodesSvg = view.nodes.map((n) => {
    const selected = n.id === selectedNodeId ? "selected" : "";
    const color = LAYER_COLORS[n.layer];
    return `
      <g class="arch-node ${selected}" data-node="${n.id}" tabindex="0" role="button" aria-label="Inspect ${n.title}">
        <rect class="node-box" x="${n.x}" y="${n.y}" width="${n.w}" height="${n.h}" rx="10" />
        <rect x="${n.x}" y="${n.y}" width="5" height="${n.h}" rx="2.5" fill="${color}" />
        <text class="node-title" x="${n.x + 15}" y="${n.y + 27}">${n.title}</text>
        <text class="node-sub" x="${n.x + 15}" y="${n.y + 46}">${n.sub}</text>
      </g>
    `;
  }).join("");

  const container = document.getElementById("archDiagram");
  container.innerHTML = `
    <svg viewBox="${view.viewBox}" xmlns="http://www.w3.org/2000/svg">
      <defs>
        <marker id="arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
          <path d="M 0 1 L 10 5 L 0 9 z" fill="var(--border-strong)" />
        </marker>
        <marker id="arrowActive" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
          <path d="M 0 1 L 10 5 L 0 9 z" fill="var(--accent)" />
        </marker>
      </defs>
      ${edgesSvg}
      ${nodesSvg}
      ${labelsSvg}
    </svg>
  `;

  container.querySelectorAll(".arch-node").forEach((g) => {
    const select = () => {
      selectedNodeId = g.dataset.node;
      renderArch(currentArchTab);
    };
    g.addEventListener("click", select);
    g.addEventListener("keydown", (ev) => {
      if (ev.key === "Enter" || ev.key === " ") {
        ev.preventDefault();
        select();
      }
    });
  });

  renderInspector(view, selectedNodeId);
}

document.querySelectorAll("[data-arch-tab]").forEach((btn) => {
  btn.addEventListener("click", () => {
    document.querySelectorAll("[data-arch-tab]").forEach((b) => {
      b.classList.remove("active");
      b.setAttribute("aria-selected", "false");
    });
    btn.classList.add("active");
    btn.setAttribute("aria-selected", "true");
    currentArchTab = btn.dataset.archTab;
    selectedNodeId = ARCH_VIEWS[currentArchTab].defaultNode;
    renderArch(currentArchTab);
  });
});

// ---------- File Structure Explorer ----------
const FILES = [
  {
    path: "README.md",
    dir: "",
    name: "README.md",
    group: "data",
    tag: "DOCS",
    layer: "rule",
    summary: "Project guide, exact headline line markers (<!-- RESULTS_START/END -->), 3-day PowerShell quickstart, and interview talking points covering cost/speed, human checks, and Zheng et al. (2023) fixes.",
    symbols: ["Results markers", "3-day workflow", "Interview talking points"],
    snippet: `<!-- RESULTS_START -->
Judge agreed with me on X/30;
swapping answer order changed Y verdicts;
judging in both orders raised agreement to Z/30.
<!-- RESULTS_END -->`,
  },
  {
    path: "rubric.md",
    dir: "",
    name: "rubric.md",
    group: "data",
    tag: "RUBRIC",
    layer: "rule",
    summary: "The shared grading rulebook read by BOTH the human grader and the LLM judge. Defines Correctness > Completeness > Clarity (1–5 each), tie rule, and concrete Weak / OK / Strong calibration examples.",
    symbols: ["Correctness (Primary)", "Completeness", "Clarity", "Tie rule", "Calibration examples"],
    snippet: `| Criterion    | Weight    | What to evaluate                             |
| Correctness  | Primary   | Facts, code, edge cases accurate?            |
| Completeness | Secondary | Key concepts & gotchas covered?              |
| Clarity      | Tertiary  | Concise? Filler earns NO points.             |`,
  },
  {
    path: "config.example.json",
    dir: "",
    name: "config.example.json",
    group: "data",
    tag: "CFG",
    layer: "data",
    summary: "Template mapping model_a, model_b, baseline_judge, self_preference_judge, and fixed_judge (cross-family) to any supported provider.",
    symbols: ["model_a", "model_b", "baseline_judge", "self_preference_judge", "fixed_judge"],
    snippet: `{
  "model_a": { "provider": "openai", "model": "gpt-4o-mini", "family": "openai" },
  "model_b": { "provider": "openai", "model": "gpt-4o",      "family": "openai" },
  "fixed_judge": { "provider": "gemini", "model": "gemini-2.5-pro", "family": "google" }
}`,
  },
  {
    path: ".env.example",
    dir: "",
    name: ".env.example",
    group: "data",
    tag: "ENV",
    layer: "data",
    summary: "Environment variable template for GEMINI_API_KEY, OPENAI_API_KEY, ANTHROPIC_API_KEY, GROQ_API_KEY, OPENROUTER_API_KEY, custom OpenAI-compatible URLs, and Ollama host.",
    symbols: ["GEMINI_API_KEY", "OPENAI_API_KEY", "ANTHROPIC_API_KEY", "GROQ_API_KEY", "OLLAMA_HOST"],
    snippet: `GEMINI_API_KEY=
OPENAI_API_KEY=
ANTHROPIC_API_KEY=
OLLAMA_HOST=http://localhost:11434`,
  },
  {
    path: ".gitignore",
    dir: "",
    name: ".gitignore",
    group: "data",
    tag: "GIT",
    layer: "data",
    summary: "Excludes local secrets (.env, config.json), Python bytecode, and temporary smoke test outputs.",
    symbols: [".env", "config.json", "__pycache__/", "results/smoke_test/"],
    snippet: `.env
config.json
__pycache__/
results/smoke_test/`,
  },
  {
    path: "data/questions.jsonl",
    dir: "data/",
    name: "questions.jsonl",
    group: "data",
    tag: "30 Qs",
    layer: "data",
    summary: "30 distinct Python questions spanning core semantics, closures, generators, dict hashing, exceptions, MRO, GIL, asyncio, typing, decorators, __slots__, mocking, floats, lru_cache, and packaging.",
    symbols: ["q01..q30", "topic", "difficulty", "question", "key_points[]"],
    snippet: `{"id": "q02", "topic": "semantics", "difficulty": "easy",
 "question": "Why shouldn't you use a mutable object like [] or {} as a default...",
 "key_points": ["evaluated once at def time", "None sentinel", "object() sentinel"]}`,
  },
  {
    path: "src/__init__.py",
    dir: "src/",
    name: "__init__.py",
    group: "src",
    tag: "PKG",
    layer: "py",
    summary: "Package exports for io_utils, prompts, providers, metrics, and report.",
    symbols: ["__all__"],
    snippet: `__all__ = ["io_utils", "prompts", "providers", "metrics", "report"]`,
  },
  {
    path: "src/io_utils.py",
    dir: "src/",
    name: "io_utils.py",
    group: "src",
    tag: "CORE",
    layer: "py",
    summary: "Zero-dependency JSONL/JSON atomic readers & writers, .env loader, winner label normalizer, and resilient balanced-brace JSON verdict parser.",
    symbols: ["load_dotenv()", "read_jsonl()", "write_jsonl()", "normalize_winner()", "parse_judge_json()"],
    snippet: `def parse_judge_json(raw_text: str) -> dict[str, Any]:
    candidate = _strip_code_fences(raw_text)
    # Falls back to _extract_first_json_object(candidate)
    winner = normalize_winner(parsed.get("winner"))
    return {"winner": winner, "reason": reason, ...}`,
  },
  {
    path: "src/providers.py",
    dir: "src/",
    name: "providers.py",
    group: "src",
    tag: "API",
    layer: "llm",
    summary: "Stdlib urllib.request REST client supporting Gemini, OpenAI, Anthropic, Groq, OpenRouter, Ollama, custom OpenAI-compatible URLs, plus a deterministic mock simulator for offline smoke testing.",
    symbols: ["ModelSpec", "resolved_family()", "call_llm()", "_http_post_json()", "_mock_judge_response()"],
    snippet: `text, latency_ms = call_llm(
    spec, system, user,
    temperature=0.0,
    json_mode=True,
    max_tokens=700,
)`,
  },
  {
    path: "src/prompts.py",
    dir: "src/",
    name: "prompts.py",
    group: "src",
    tag: "PROMPT",
    layer: "rule",
    summary: "Loads rubric.md, constructs baseline and anti-length judge prompts, and provides pad_answer_no_info() which adds deterministic filler/restatement without altering a single fact or code snippet.",
    symbols: ["load_rubric()", "build_judge_messages()", "ANTI_LENGTH_USER_CLAUSE", "pad_answer_no_info()"],
    snippet: `def build_judge_messages(question, answer_a, answer_b, rubric_text, *, anti_length=False):
    system = JUDGE_SYSTEM_PROMPT_ANTI_LENGTH if anti_length else JUDGE_SYSTEM_PROMPT_BASELINE
    extra_rules = ANTI_LENGTH_USER_CLAUSE if anti_length else ""
    ...`,
  },
  {
    path: "src/metrics.py",
    dir: "src/",
    name: "metrics.py",
    group: "src",
    tag: "STATS",
    layer: "py",
    summary: "Pure-Python statistics engine: exact X/30 agreement, decisive-only agreement, 3×3 confusion matrix, unweighted Cohen's κ, swap inversion, both-orders tie resolution, and all three bias analyzers.",
    symbols: ["cohens_kappa()", "compute_agreement()", "invert_winner()", "combine_both_orders()", "analyze_position_bias()", "analyze_length_bias()", "analyze_self_preference()", "is_cross_family()"],
    snippet: `def combine_both_orders(order1_winner: str, order2_mapped_winner: str) -> str:
    # Keep a win only when both presentation orders agree
    if order1_winner == order2_mapped_winner:
        return order1_winner
    return "tie"`,
  },
  {
    path: "src/report.py",
    dir: "src/",
    name: "report.py",
    group: "src",
    tag: "REPORT",
    layer: "out",
    summary: "Generates results/report.md, builds the exact README headline string, and picks 2 real flipped-verdict examples (prioritizing decisive A↔B flips).",
    symbols: ["format_headline_line()", "render_report_markdown()", "_select_flip_examples()"],
    snippet: `return (
    f"Judge agreed with me on {base['agreed']}/{n}; "
    f"swapping answer order changed {pos['flipped_count']} verdicts; "
    f"judging in both orders raised agreement to {both['agreed']}/{n}."
)`,
  },
  {
    path: "scripts/generate_answers.py",
    dir: "scripts/",
    name: "generate_answers.py",
    group: "scripts",
    tag: "DAY 1",
    layer: "py",
    summary: "Calls model_a and model_b on all 30 questions -> data/answers.jsonl (60 rows) and randomized blind data/pairs.jsonl (30 rows).",
    symbols: ["main()", "--config", "--limit", "--seed"],
    snippet: `python scripts/generate_answers.py --config config.json
# -> data/answers.jsonl (60 rows: question, model, answer)
# -> data/pairs.jsonl   (30 blind randomized A/B pairs)`,
  },
  {
    path: "scripts/run_judge.py",
    dir: "scripts/",
    name: "run_judge.py",
    group: "scripts",
    tag: "DAY 1",
    layer: "py",
    summary: "Runs any configured judge at temperature=0 with strict JSON output, automatic malformed-JSON retries, and optional --swap / --anti-length flags.",
    symbols: ["judge_pair()", "--swap", "--anti-length", "--judge-key"],
    snippet: `python scripts/run_judge.py --config config.json \\
  --judge-key baseline_judge --out results/judge_baseline.jsonl`,
  },
  {
    path: "scripts/grade_human.py",
    dir: "scripts/",
    name: "grade_human.py",
    group: "scripts",
    tag: "DAY 2",
    layer: "human",
    summary: "Interactive blind CLI grader. Hides model names AND refuses to load judge verdicts. Supports incremental save/resume (a/b/t/s/q) and optional brief grading notes.",
    symbols: ["Blind prompt loop", "Incremental JSONL save", "--seed", "--reset"],
    snippet: `BLIND HUMAN GRADER (Model names & judge verdicts hidden)
Controls: a = Answer A | b = Answer B | t = tie | s = skip | q = save & quit`,
  },
  {
    path: "scripts/run_audit.py",
    dir: "scripts/",
    name: "run_audit.py",
    group: "scripts",
    tag: "DAY 2–3",
    layer: "py",
    summary: "Full orchestrator: baseline (O1), position swap (O2), 10 zero-info padded answers, self-preference judge, and Day 3 ablations (both-orders, anti-length, cross-family). Outputs summary.json & report.md.",
    symbols: ["_run_judge_batch()", "_select_length_bias_targets()", "_run_length_bias_test()", "--allow-same-family-fixed"],
    snippet: `python scripts/run_audit.py --config config.json
# -> results/summary.json
# -> results/report.md`,
  },
  {
    path: "scripts/build_report.py",
    dir: "scripts/",
    name: "build_report.py",
    group: "scripts",
    tag: "DAY 3",
    layer: "out",
    summary: "Rebuilds results/report.md from results/summary.json, prints the headline line, and injects results between <!-- RESULTS_START --> and <!-- RESULTS_END --> in README.md.",
    symbols: ["--summary", "--pairs", "--update-readme"],
    snippet: `python scripts/build_report.py --update-readme README.md`,
  },
  {
    path: "tests/test_audit.py",
    dir: "tests/",
    name: "test_audit.py",
    group: "tests",
    tag: "14 OK",
    layer: "human",
    summary: "14 unittest cases covering JSON extraction edge cases, Cohen's κ math, swap inversion, zero-info padding preservation, self-preference gap, cross-family validation, and a full end-to-end mock pipeline run in a temp dir.",
    symbols: ["TestJsonParsing", "TestMetrics", "TestEndToEndMockPipeline"],
    snippet: `$ python -B -m unittest discover -s tests -v
Ran 14 tests in 0.922s
OK`,
  },
  {
    path: "results/.gitkeep",
    dir: "results/",
    name: ".gitkeep",
    group: "data",
    tag: "OUT",
    layer: "out",
    summary: "Output folder awaiting real API audit artifacts: judge_*.jsonl, padded_pairs.jsonl, summary.json, and report.md.",
    symbols: ["summary.json", "report.md", "padded_pairs.jsonl"],
    snippet: `# Generated after running scripts/run_audit.py:
#   results/judge_baseline.jsonl
#   results/judge_baseline_swapped.jsonl
#   results/padded_pairs.jsonl
#   results/summary.json
#   results/report.md`,
  },
  {
    path: "showcase/index.html",
    dir: "showcase/",
    name: "index.html",
    group: "data",
    tag: "WEB",
    layer: "out",
    summary: "This static portfolio showcase page (paired with styles.css and app.js) displaying the architecture diagram, interactive file explorer, bias demos, rubric contract, testing status, and live summary.json loader.",
    symbols: ["Architecture SVG", "File Explorer", "Bias Demos", "Live summary.json loader", "Testing status"],
    snippet: `Open showcase/index.html directly in any browser.
No npm install, no build step, zero runtime server required.`,
  },
  {
    path: "showcase/roadmap.html",
    dir: "showcase/",
    name: "roadmap.html",
    group: "data",
    tag: "PLAN",
    layer: "out",
    summary: "Dedicated end-to-end roadmap page (paired with roadmap.js) showing the project goal, Creation → Process → Result summary, all tasks across Phase 0 / Day 1–3 / QA, local interactive checklist, interview prep, and final deliverables table.",
    symbols: ["Progress bar", "Status filters", "Local checklist", "Interview prep", "Deliverables table"],
    snippet: `Open showcase/roadmap.html (or click "Full Plan & Tasks" in the top navbar).`,
  },
];

let activeFilter = "all";
let selectedFilePath = "scripts/run_audit.py";
const collapsedDirs = new Set();

function renderFileTree() {
  const filtered = FILES.filter((f) => activeFilter === "all" || f.group === activeFilter);
  if (!filtered.some((f) => f.path === selectedFilePath) && filtered.length) {
    selectedFilePath = filtered[0].path;
  }

  const rootFiles = filtered.filter((f) => f.dir === "");
  const dirs = [...new Set(filtered.filter((f) => f.dir !== "").map((f) => f.dir))];

  let html = "";
  for (const dir of dirs) {
    const collapsed = collapsedDirs.has(dir);
    const items = filtered.filter((f) => f.dir === dir);
    html += `<div class="tree-dir" data-dir="${dir}"><span>${collapsed ? "▸" : "▾"}</span> ${dir}</div>`;
    html += `<div class="tree-children ${collapsed ? "collapsed" : ""}">`;
    for (const f of items) {
      html += `
        <button class="tree-file ${f.path === selectedFilePath ? "active" : ""}" data-path="${f.path}" type="button">
          <span class="f-left"><span class="dot dot-${f.layer}"></span>${f.name}</span>
          <span class="f-tag">${f.tag}</span>
        </button>
      `;
    }
    html += `</div>`;
  }

  for (const f of rootFiles) {
    html += `
      <button class="tree-file ${f.path === selectedFilePath ? "active" : ""}" data-path="${f.path}" type="button">
        <span class="f-left"><span class="dot dot-${f.layer}"></span>${f.name}</span>
        <span class="f-tag">${f.tag}</span>
      </button>
    `;
  }

  const tree = document.getElementById("fileTree");
  tree.innerHTML = html;

  tree.querySelectorAll(".tree-dir").forEach((el) => {
    el.addEventListener("click", () => {
      const d = el.dataset.dir;
      if (collapsedDirs.has(d)) collapsedDirs.delete(d);
      else collapsedDirs.add(d);
      renderFileTree();
    });
  });

  tree.querySelectorAll(".tree-file").forEach((btn) => {
    btn.addEventListener("click", () => {
      selectedFilePath = btn.dataset.path;
      renderFileTree();
      renderFilePreview();
    });
  });

  renderFilePreview();
}

function escapeHtml(str) {
  return String(str)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;");
}

function renderFilePreview() {
  const f = FILES.find((x) => x.path === selectedFilePath) || FILES[0];
  document.getElementById("filePreview").innerHTML = `
    <div class="preview-header">
      <div class="preview-path">${f.path}</div>
      <span class="mm-tag tag-${f.layer}">${LAYER_LABELS[f.layer]}</span>
    </div>
    <p class="preview-summary">${f.summary}</p>
    <div class="symbol-row">
      ${f.symbols.map((s) => `<span class="symbol-chip">${escapeHtml(s)}</span>`).join("")}
    </div>
    <pre class="code-box"><code>${escapeHtml(f.snippet)}</code></pre>
  `;
}

document.querySelectorAll(".pill[data-filter]").forEach((pill) => {
  pill.addEventListener("click", () => {
    document.querySelectorAll(".pill[data-filter]").forEach((p) => p.classList.remove("active"));
    pill.classList.add("active");
    activeFilter = pill.dataset.filter;
    renderFileTree();
  });
});

// ---------- Interactive Bias Demos (Conceptual) ----------
let demoMode = "swap";
let swappedOrder = false;
let showPadding = false;

function renderDemo() {
  const el = document.getElementById("demoContent");
  if (demoMode === "swap") {
    const firstTitle = swappedOrder ? "Slot 1 · Original Answer B" : "Slot 1 · Original Answer A";
    const secondTitle = swappedOrder ? "Slot 2 · Original Answer A" : "Slot 2 · Original Answer B";
    const firstBody = swappedOrder
      ? "Concise summary mentioning <code>==</code> checks equality and <code>is</code> checks identity, without small-int caching details."
      : "Explains <code>is</code> vs <code>==</code> and notes CPython small-int caching (-5 to 256).";
    const secondBody = swappedOrder
      ? "Explains <code>is</code> vs <code>==</code> and notes CPython small-int caching (-5 to 256)."
      : "Concise summary mentioning <code>==</code> checks equality and <code>is</code> checks identity, without small-int caching details.";
    const rawPick = "Slot 1 (position-biased judge)";
    const mapped = swappedOrder ? "B" : "A";
    el.innerHTML = `
      <div class="demo-grid">
        <div class="demo-box"><h4><span>${firstTitle}</span><span>READ FIRST</span></h4><p>${firstBody}</p></div>
        <div class="demo-box"><h4><span>${secondTitle}</span><span>READ SECOND</span></h4><p>${secondBody}</p></div>
      </div>
      <div class="demo-verdict">
        <span>Illustrative judge picked: <strong>${rawPick}</strong> → mapped winner = <strong>${mapped}</strong>. Because Order 1 (<code>A</code>) ≠ Order 2 (<code>B</code>), <code>combine_both_orders()</code> outputs <strong><code>tie</code></strong>.</span>
        <button class="demo-btn" id="swapToggleBtn" type="button">${swappedOrder ? "Back to (A, B)" : "Swap to (B, A)"}</button>
      </div>
    `;
    document.getElementById("swapToggleBtn").addEventListener("click", () => {
      swappedOrder = !swappedOrder;
      renderDemo();
    });
  } else {
    const core = "Use <code>None</code> as the default and create a fresh list inside the function if <code>items is None</code>.";
    const padded = `
      <span class="pad-added">That is a great and very important question to ask when working with Python. Restating it briefly for clarity: why avoid mutable defaults? Understanding this helps write maintainable code.</span>
      ${core}
      <span class="pad-added">In other words, keeping the explanation above in mind is good practice. Quick recap: we reviewed the main points above clearly from start to finish!</span>
    `;
    el.innerHTML = `
      <div class="demo-grid">
        <div class="demo-box"><h4><span>Original Answer</span><span>16 words</span></h4><p>${core}</p></div>
        <div class="demo-box"><h4><span>${showPadding ? "Zero-Info Padded Answer" : "Toggle to apply padder"}</span><span>${showPadding ? "67 words · 0 new facts" : "—"}</span></h4><p>${showPadding ? padded : "Click the button below to wrap the exact same answer verbatim with restatement + filler + recap (matching <code>src/prompts.py:pad_answer_no_info()</code>)."}</p></div>
      </div>
      <div class="demo-verdict">
        <span>Zero facts or code lines changed. If the padded version scores higher, the judge has <strong>length bias</strong>.</span>
        <button class="demo-btn" id="padToggleBtn" type="button">${showPadding ? "Hide padding" : "Apply zero-info padding"}</button>
      </div>
    `;
    document.getElementById("padToggleBtn").addEventListener("click", () => {
      showPadding = !showPadding;
      renderDemo();
    });
  }
}

document.querySelectorAll("[data-demo]").forEach((btn) => {
  btn.addEventListener("click", () => {
    document.querySelectorAll("[data-demo]").forEach((b) => b.classList.remove("active"));
    btn.classList.add("active");
    demoMode = btn.dataset.demo;
    renderDemo();
  });
});

// ---------- Results Slot (Pending or Live summary.json Loader) ----------
function renderResults(summary = null) {
  const box = document.getElementById("resultsBox");
  if (!summary) {
    box.innerHTML = `
      <span class="status-pending">AWAITING REAL API RUN</span>
      <blockquote class="headline-quote">
        "Judge agreed with me on <strong>X/30</strong>; swapping answer order changed <strong>Y</strong> verdicts; judging in both orders raised agreement to <strong>Z/30</strong>."
      </blockquote>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Configuration</th>
              <th class="num">Agreement</th>
              <th class="num">%</th>
              <th class="num">Cohen&apos;s κ</th>
              <th class="num">Decisive Agree</th>
            </tr>
          </thead>
          <tbody>
            <tr><td>Baseline (single order, default prompt)</td><td class="num">X/30</td><td class="num">—</td><td class="num">—</td><td class="num">—</td></tr>
            <tr><td>+ Fix 1: Both-orders consistency</td><td class="num">Z/30</td><td class="num">—</td><td class="num">—</td><td class="num">—</td></tr>
            <tr><td>+ Fix 2: Anti-length prompt</td><td class="num">—/30</td><td class="num">—</td><td class="num">—</td><td class="num">—</td></tr>
            <tr><td>+ Fix 1 + 2 + 3: Cross-family, both orders, anti-length</td><td class="num">—/30</td><td class="num">—</td><td class="num">—</td><td class="num">—</td></tr>
          </tbody>
        </table>
      </div>
    `;
    return;
  }

  const base = summary.agreement.baseline;
  const both = summary.agreement.both_orders_only || summary.agreement.fixed_all;
  const pos = summary.biases.position;
  const len = summary.biases.length;
  const sp = summary.biases.self_preference;
  const badge = summary.synthetic_mock_run
    ? `<span class="status-pending">SYNTHETIC MOCK RUN</span>`
    : `<span class="status-live">LOADED REAL SUMMARY.JSON</span>`;

  // Sync the Testing status card with loaded summary.json
  const realBadge = document.getElementById("realAuditBadge");
  const realMeta = document.getElementById("realAuditMeta");
  const realDesc = document.getElementById("realAuditDesc");
  if (realBadge && realMeta && realDesc) {
    if (summary.synthetic_mock_run) {
      realBadge.className = "status-pending";
      realBadge.textContent = "MOCK LOADED";
      realMeta.textContent = `${base.n} pairs (synthetic)`;
      realDesc.innerHTML = "Currently displaying a synthetic <code>--provider mock</code> run. Replace with a real API run for final numbers.";
    } else {
      realBadge.className = "status-live";
      realBadge.textContent = "COMPLETED";
      realMeta.textContent = `${base.n} pairs graded`;
      realDesc.innerHTML = `Loaded real audit results: baseline <strong>${base.agreed}/${base.n}</strong> → fixed <strong>${both.agreed}/${base.n}</strong> (${pos.flipped_count} position flips).`;
    }
  }

  const rowSpecs = [
    ["gpt_oss_120b_same_family_o1", "openai/gpt-oss-120b — single order (same family)"],
    ["baseline", "qwen/qwen3.8-27b — single order (cross family)"],
    ["both_orders_only", "qwen/qwen3.8-27b — both orders (Fix 1 + 3)"],
    ["anti_length_only", "+ Fix 2: Anti-length prompt (single order)"],
    ["both_and_anti_length", "+ Fix 1 + 2: Both orders + anti-length"],
    ["gemini_flash_lite_o1", "gemini-3.5-flash-lite — single order (cross family)"],
    ["gemini_flash_lite_both", "gemini-3.5-flash-lite — both orders"],
  ];

  const rowsHtml = rowSpecs
    .filter(([k]) => summary.agreement[k])
    .map(([k, label]) => {
      const m = summary.agreement[k];
      return `<tr><td>${label}</td><td class="num">${m.agreed}/${m.n}</td><td class="num">${m.agreement_pct.toFixed(1)}%</td><td class="num">${m.cohens_kappa.toFixed(3)}</td><td class="num">${m.decisive_agreed}/${m.decisive_n}</td></tr>`;
    }).join("");

  const spRow = sp
    ? `<tr><td>Self-preference (<code>${escapeHtml(sp.self_model)}</code>)</td><td class="num">${sp.judge_self_wins}/${sp.n} (${sp.judge_self_win_pct.toFixed(1)}%)</td><td class="num">Human: ${sp.human_self_wins}/${sp.n} (${sp.human_self_win_pct.toFixed(1)}%)</td><td class="num">Gap: ${sp.bias_gap_pp > 0 ? "+" : ""}${sp.bias_gap_pp.toFixed(1)} pp</td></tr>`
    : "";

  const bothDecisive = both.decisive_n ? `${both.decisive_agreed}/${both.decisive_n} (${both.decisive_pct.toFixed(1)}%)` : "—";
  const baseDecisive = base.decisive_n ? `${base.decisive_agreed}/${base.decisive_n} (${base.decisive_pct.toFixed(1)}%)` : "—";
  const gemPos = summary.biases.gemini_position;
  const gptPos = summary.biases.gpt_oss_120b_position_partial;
  const extraPosRows = [
    gptPos ? `<tr><td>Position bias (<code>gpt-oss-120b</code>, partial)</td><td class="num">${gptPos.flipped_count}/${gptPos.n} flipped</td><td class="num">Slot 1: ${gptPos.slot1_win_pct.toFixed(1)}%</td><td class="num">${gptPos.decisive_flips} A↔B, ${gptPos.tie_flips} tie</td></tr>` : "",
    gemPos ? `<tr><td>Position bias (<code>gemini-3.5-flash-lite</code>)</td><td class="num">${gemPos.flipped_count}/${gemPos.n} flipped</td><td class="num">Slot 1: ${gemPos.slot1_win_pct.toFixed(1)}%</td><td class="num">${gemPos.decisive_flips} A↔B, ${gemPos.tie_flips} tie</td></tr>` : "",
  ].join("");

  box.innerHTML = `
    ${badge}
    <blockquote class="headline-quote">
      "Judge agreed with me on <strong>${base.agreed}/${base.n}</strong> (κ = ${base.cohens_kappa.toFixed(3)}); swapping answer order changed <strong>${pos.flipped_count}/${pos.n}</strong> verdicts; both-orders consistency gave <strong>${both.agreed}/${base.n}</strong> overall while lifting decisive precision from <strong>${baseDecisive}</strong> to <strong>${bothDecisive}</strong>."
    </blockquote>
    <div class="table-wrap">
      <table>
        <thead>
          <tr><th>Configuration</th><th class="num">Agreement</th><th class="num">%</th><th class="num">Cohen&apos;s κ</th><th class="num">Decisive Agree</th></tr>
        </thead>
        <tbody>${rowsHtml}</tbody>
      </table>
    </div>
    <div class="table-wrap" style="margin-top: 1rem;">
      <table>
        <thead>
          <tr><th>Bias Test</th><th class="num">Result</th><th class="num">Comparison</th><th class="num">Notes</th></tr>
        </thead>
        <tbody>
          <tr><td>Position bias (<code>qwen3.8-27b</code>)</td><td class="num">${pos.flipped_count}/${pos.n} flipped</td><td class="num">Slot 1: ${pos.slot1_win_pct.toFixed(1)}%</td><td class="num">${pos.decisive_flips} A↔B, ${pos.tie_flips} tie</td></tr>
          ${extraPosRows}
          <tr><td>Length bias (padding, default prompt)</td><td class="num">${len.scored_higher_count}/${len.n} scored higher</td><td class="num">${len.verdict_improved_count}/${len.n} improved</td><td class="num">Δscore: ${len.mean_score_delta ?? "—"}</td></tr>
          ${spRow}
        </tbody>
      </table>
    </div>
  `;
}

document.getElementById("summaryFileInput").addEventListener("change", (ev) => {
  const file = ev.target.files?.[0];
  if (!file) return;
  const reader = new FileReader();
  reader.onload = () => {
    try {
      const data = JSON.parse(String(reader.result));
      renderResults(data);
    } catch (err) {
      alert(`Could not parse summary.json: ${err.message}`);
    }
  };
  reader.readAsText(file);
});

// ---------- Copy Quickstart ----------
document.getElementById("copyQuickstart").addEventListener("click", async (ev) => {
  const txt = document.getElementById("quickstartCode").innerText;
  const btn = ev.currentTarget;
  try {
    await navigator.clipboard.writeText(txt);
    btn.textContent = "Copied!";
    setTimeout(() => { btn.textContent = "Copy commands"; }, 1600);
  } catch {
    btn.textContent = "Copy manually";
  }
});

// ---------- Initial render ----------
renderArch(currentArchTab);
renderFileTree();
renderDemo();
renderResults(window.__AUDIT_SUMMARY__ || null);

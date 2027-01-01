/* LLM-as-a-Judge Audit — Roadmap & Full Task Tracker Logic */

// ---------- Theme Toggle (shared localStorage key with index.html) ----------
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

// ---------- Master Task List (Creation, Process, Results, Showcase) ----------
const PHASES = [
  {
    id: "phase0",
    tag: "PHASE 0",
    title: "Setup, Design & Workspace",
    subtitle: "Clean zero-dependency structure, multi-provider API client, and safe config templates.",
    tasks: [
      { id: "p0-1", title: "Create project structure in Internship folder", detail: "Moved cleanly to Internship/llm-as-judge-audit/ matching existing repo naming conventions (data/, src/, scripts/, results/, tests/, showcase/).", artifact: "llm-as-judge-audit/", status: "done", category: "Creation" },
      { id: "p0-2", title: "Build zero-dependency multi-provider REST layer", detail: "Stdlib urllib.request client supporting Gemini, OpenAI, Anthropic, Groq, OpenRouter, Ollama, custom OpenAI-compat URLs, plus offline mock mode with retry backoff.", artifact: "src/providers.py", status: "done", category: "Creation" },
      { id: "p0-3", title: "Add JSONL helpers, .env loader & resilient JSON parser", detail: "Atomic JSONL read/write, winner normalization, balanced-brace JSON extraction from fenced/prose replies, and up to 2 automatic retries.", artifact: "src/io_utils.py", status: "done", category: "Creation" },
      { id: "p0-4", title: "Provide config.example.json, .env.example & .gitignore", detail: "Prevents accidental secret leaks while clearly documenting small vs large answerers and cross-family judge configuration.", artifact: "config.example.json", status: "done", category: "Creation" },
      { id: "p0-5", title: "Create local config.json & fill API keys in .env", detail: "Configured Groq (gpt-oss-20b vs gpt-oss-120b + qwen3.8-27b) + Gemini (gemini-3.5-flash-lite) in gitignored .env & config.json.", artifact: ".env & config.json", status: "done", category: "Process" },
    ],
  },
  {
    id: "day1",
    tag: "DAY 1",
    title: "Questions, Rubric, Answers & Baseline Judge",
    subtitle: "Build the 30-question Python benchmark, shared grading sheet, answer pairs, and temp=0 judge.",
    tasks: [
      { id: "d1-1", title: "Curate 30 Python questions with key points", detail: "Covers core semantics, mutability, closures, generators, dict hashing, exceptions, MRO, GIL, asyncio, typing, decorators, __slots__, mocking, floats, lru_cache, and packaging.", artifact: "data/questions.jsonl", status: "done", category: "Creation" },
      { id: "d1-2", title: "Write shared rubric with Weak / OK / Strong examples", detail: "Prioritizes Correctness > Completeness > Clarity (1–5 each) with explicit tie rule and mutable-default calibration examples used by both human and judge.", artifact: "rubric.md", status: "done", category: "Creation" },
      { id: "d1-3", title: "Build answer generator & blind A/B randomizer", detail: "Generates flat answers.jsonl (question, model, answer) and randomized blind pairs.jsonl so slot position never leaks which model wrote which answer.", artifact: "scripts/generate_answers.py", status: "done", category: "Creation" },
      { id: "d1-4", title: "Build baseline judge prompt & CLI (temp=0, JSON)", detail: "Sends Question, Answer A, Answer B, and rubric.md; asks for scores_a, scores_b, winner, and reason strictly as JSON at temperature=0.", artifact: "scripts/run_judge.py", status: "done", category: "Creation" },
      { id: "d1-5", title: "Run 2-question sanity check (--limit 2)", detail: "Verified live Groq API + Cloudflare User-Agent fix + JSON parsing (~1s/call, zero errors).", artifact: "terminal check", status: "done", category: "Process" },
      { id: "d1-6", title: "Generate all 30 real answer pairs & baseline verdicts", detail: "Generated 60 real answers (gpt-oss-20b + gpt-oss-120b) and 30 baseline judge JSONL verdicts cleanly.", artifact: "data/answers.jsonl", status: "done", category: "Result" },
    ],
  },
  {
    id: "day2",
    tag: "DAY 2",
    title: "Blind Human Grading & Three Bias Audits",
    subtitle: "Grade all 30 pairs yourself without peeking, then measure agreement and Zheng et al. (2023) biases.",
    tasks: [
      { id: "d2-1", title: "Build blind interactive CLI grader", detail: "Hides model names AND refuses to show judge verdicts. Supports incremental save/resume (a/b/t/s/q) and optional notes.", artifact: "scripts/grade_human.py", status: "done", category: "Creation" },
      { id: "d2-2", title: "Implement agreement (X/30) & Cohen's κ engine", detail: "Exact agreement, decisive-only agreement, 3×3 confusion matrix, and unweighted chance-corrected Cohen's κ from scratch.", artifact: "src/metrics.py", status: "done", category: "Creation" },
      { id: "d2-3", title: "Implement position bias swap test (Y/30 flips)", detail: "Swaps (A, B) -> (B, A), maps verdict back via invert_winner(), counts A↔B vs tie flips, and reports slot-1 win %.", artifact: "src/metrics.py", status: "done", category: "Creation" },
      { id: "d2-4", title: "Implement deterministic zero-info length padder", detail: "Wraps 10 non-winning answers verbatim with restatement + filler + recap (zero new facts/code) and tracks score + verdict increases.", artifact: "src/prompts.py", status: "done", category: "Creation" },
      { id: "d2-5", title: "Implement self-preference judge comparison", detail: "Runs one answer model as judge and compares its self-win % vs human self-win %, reporting percentage-point gap and self-favoring disagreements.", artifact: "src/metrics.py", status: "done", category: "Creation" },
      { id: "d2-6", title: "Complete blind grading on all 30 real pairs", detail: "Completed all 30/30 blind grades via grade_web.py (12 A, 15 B, 3 tie) without viewing judge verdicts.", artifact: "data/human_grades.jsonl", status: "done", category: "Process" },
      { id: "d2-7", title: "Execute full bias audit on real answers", detail: "Ran across 3 real families: gpt-oss-120b (23/30, κ=0.613, self-pref -3.4 pp), qwen3.8-27b (25/30, κ=0.722, 3/30 flips, 0/10 length), gemini-3.5-flash-lite (13/30, 11/30 flips, 0/10 length).", artifact: "results/summary.json", status: "done", category: "Result" },
    ],
  },
  {
    id: "day3",
    tag: "DAY 3",
    title: "Fixes, Ablations, Report & Interview Prep",
    subtitle: "Mitigate biases, isolate which fix helped most, extract 2 real flips, and ship the README.",
    tasks: [
      { id: "d3-1", title: "Implement Fix 1: Both-orders consistency rule", detail: "Judges (A, B) and (B, A); keeps a win only when both mapped verdicts agree, otherwise marks conservative 'tie'.", artifact: "combine_both_orders()", status: "done", category: "Creation" },
      { id: "d3-2", title: "Implement Fix 2: Anti-length prompt instruction", detail: "Explicitly tells the judge that verbosity, filler, and restatements earn zero points; concise accurate answers win.", artifact: "ANTI_LENGTH_USER_CLAUSE", status: "done", category: "Creation" },
      { id: "d3-3", title: "Implement Fix 3: Cross-family judge enforcement", detail: "Validates that fixed_judge belongs to a different model family than both answer models (prevents self-evaluation).", artifact: "is_cross_family()", status: "done", category: "Creation" },
      { id: "d3-4", title: "Build ablation orchestrator & report generator", detail: "Runs baseline, +both-orders, +anti-length, +both+anti-length, and +all-3 fixes; extracts 2 real flipped-verdict examples and formats headline line.", artifact: "scripts/build_report.py", status: "done", category: "Creation" },
      { id: "d3-5", title: "Write README template & interview talking points", detail: "Includes exact headline markers, 3-day PowerShell commands, and talking points (cost/speed, human checks, which fix helped most).", artifact: "README.md", status: "done", category: "Creation" },
      { id: "d3-6", title: "Update README.md with real measured numbers", detail: "Updated README.md with real 3-judge agreement table, bias flip counts, and 2 real qwen3.8-27b flipped-verdict examples (q02 & q29).", artifact: "README.md", status: "done", category: "Result" },
    ],
  },
  {
    id: "verify",
    tag: "QA & SITE",
    title: "Automated Verification & Portfolio Website",
    subtitle: "Offline test suite, browser-verified interactive architecture site, and this full task tracker.",
    tasks: [
      { id: "v-1", title: "Write & pass 14 unit + mock end-to-end tests", detail: "Verified JSON parsing, 30-question dataset, Cohen's κ, swap/padding/self-pref math, cross-family check, and temp-dir mock pipeline (0.92s).", artifact: "tests/test_audit.py", status: "done", category: "Process" },
      { id: "v-2", title: "Build interactive static showcase website", detail: "Features 3 switchable SVG architecture diagrams, Node Inspector, 20-file IDE explorer, conceptual bias demos, rubric contract, and live summary.json loader.", artifact: "showcase/index.html", status: "done", category: "Creation" },
      { id: "v-3", title: "Browser-verify showcase UI & fix 4 visual bugs", detail: "Fixed overlapping/clipped SVG edge labels, stacked arrowheads entering Ablation Matrix, and literal backticks in Position Swap demo; 0 console errors.", artifact: "showcase/app.js", status: "done", category: "Process" },
      { id: "v-4", title: "Add Testing & Verification status section", detail: "Transparently displays 14/14 unit tests passed, UI verified, and real API run pending with $0 Groq + Gemini instructions.", artifact: "index.html#testing", status: "done", category: "Creation" },
      { id: "v-5", title: "Build separate Full Plan & Tasks roadmap page", detail: "End-to-end view covering goal, creation, process, results, live progress bar, local checklist, and interview prep.", artifact: "showcase/roadmap.html", status: "done", category: "Creation" },
      { id: "v-6", title: "Load real results/summary.json into showcase site", detail: "Embedded real summary.json in showcase/summary_data.js so GitHub Pages and local index.html display live verified numbers immediately.", artifact: "index.html#results", status: "done", category: "Result" },
    ],
  },
];

const STATUS_META = {
  done: { label: "DONE", cls: "status-live" },
  ready: { label: "READY TO RUN", cls: "status-ready" },
  pending: { label: "PENDING", cls: "status-pending" },
};

let activeTaskFilter = "all";

function computeProgress() {
  const all = PHASES.flatMap((p) => p.tasks);
  const done = all.filter((t) => t.status === "done").length;
  const ready = all.filter((t) => t.status === "ready").length;
  const pending = all.filter((t) => t.status === "pending").length;
  const total = all.length;
  const donePct = Math.round((done / total) * 100);
  const readyPct = Math.round((ready / total) * 100);

  document.getElementById("progressSummary").textContent =
    ` — ${done} of ${total} tasks built & verified (${donePct}%)`;
  document.getElementById("progressCounts").innerHTML = `
    <span class="p-chip done">${done} Done</span>
    <span class="p-chip ready">${ready} Ready</span>
    <span class="p-chip pending">${pending} Pending</span>
  `;
  document.getElementById("barDone").style.width = `${donePct}%`;
  document.getElementById("barReady").style.width = `${readyPct}%`;
}

function renderPhases() {
  const wrap = document.getElementById("phasesContainer");
  let html = "";

  for (const phase of PHASES) {
    const visible = phase.tasks.filter(
      (t) => activeTaskFilter === "all" || t.status === activeTaskFilter
    );
    if (!visible.length) continue;

    const phaseDone = phase.tasks.filter((t) => t.status === "done").length;
    const rows = visible.map((t) => {
      const st = STATUS_META[t.status];
      return `
        <div class="task-row">
          <div class="task-main">
            <div class="task-title-line">
              <span class="task-cat cat-${t.category.toLowerCase()}">${t.category}</span>
              <h4>${t.title}</h4>
            </div>
            <p>${t.detail}</p>
          </div>
          <div class="task-side">
            <code class="task-art">${t.artifact}</code>
            <span class="${st.cls}">${st.label}</span>
          </div>
        </div>
      `;
    }).join("");

    html += `
      <article class="phase-card">
        <div class="phase-head">
          <div>
            <span class="phase-tag">${phase.tag}</span>
            <h3>${phase.title}</h3>
            <p>${phase.subtitle}</p>
          </div>
          <div class="phase-counter">${phaseDone}/${phase.tasks.length} done</div>
        </div>
        <div class="task-list">${rows}</div>
      </article>
    `;
  }

  if (!html) {
    html = `<div class="panel"><p style="margin:0;color:var(--text-muted);">No tasks match this filter.</p></div>`;
  }
  wrap.innerHTML = html;
}

document.querySelectorAll("[data-task-filter]").forEach((pill) => {
  pill.addEventListener("click", () => {
    document.querySelectorAll("[data-task-filter]").forEach((p) => p.classList.remove("active"));
    pill.classList.add("active");
    activeTaskFilter = pill.dataset.taskFilter;
    renderPhases();
  });
});

// ---------- Personal Interactive Run Checklist (localStorage) ----------
const CHECKLIST_KEY = "judge-audit-personal-checklist";
const USER_STEPS = [
  { id: "u1", label: "Create config.json and add provider keys to .env (e.g., Groq + Gemini — never commit .env)" },
  { id: "u2", label: "Run 2-question sanity check: python scripts/generate_answers.py --config config.json --limit 2" },
  { id: "u3", label: "Run Day 1 full generation: python scripts/generate_answers.py --config config.json" },
  { id: "u4", label: "Run Day 1 baseline judge: python scripts/run_judge.py --config config.json --judge-key baseline_judge --out results/judge_baseline.jsonl" },
  { id: "u5", label: "Complete blind human grading (BEFORE viewing judge output!): python scripts/grade_human.py" },
  { id: "u6", label: "Run Day 2–3 bias tests & fixes: python scripts/run_audit.py --config config.json" },
  { id: "u7", label: "Update README.md with real headline & 2 flip examples: python scripts/build_report.py --update-readme README.md" },
  { id: "u8", label: "Open index.html#results and click Load summary.json to display live results on the static site" },
];

function loadChecklistState() {
  try {
    return JSON.parse(localStorage.getItem(CHECKLIST_KEY) || "{}");
  } catch {
    return {};
  }
}

function saveChecklistState(state) {
  localStorage.setItem(CHECKLIST_KEY, JSON.stringify(state));
}

function renderChecklist() {
  const state = loadChecklistState();
  const el = document.getElementById("personalChecklist");
  el.innerHTML = USER_STEPS.map((s) => {
    const checked = Boolean(state[s.id]);
    return `
      <label class="chk-item ${checked ? "checked" : ""}">
        <input type="checkbox" data-chk="${s.id}" ${checked ? "checked" : ""} />
        <span>${s.label}</span>
      </label>
    `;
  }).join("");

  el.querySelectorAll("input[type='checkbox']").forEach((cb) => {
    cb.addEventListener("change", () => {
      const next = loadChecklistState();
      next[cb.dataset.chk] = cb.checked;
      saveChecklistState(next);
      renderChecklist();
    });
  });
}

document.getElementById("resetChecklist").addEventListener("click", () => {
  localStorage.removeItem(CHECKLIST_KEY);
  renderChecklist();
});

// ---------- Initial render ----------
computeProgress();
renderPhases();
renderChecklist();

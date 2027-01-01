#!/usr/bin/env python3
"""Day 2: Zero-dependency blind side-by-side web grader (saves to data/human_grades.jsonl).

Strictly hides model names and NEVER reads or exposes any judge verdict files.
"""

from __future__ import annotations

import argparse
import json
import random
import sys
import webbrowser
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import urlparse

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.io_utils import read_jsonl, write_jsonl

HTML_PAGE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>Blind Human Grader — LLM-as-a-Judge Audit</title>
<style>
  :root {
    --bg: #0f1117; --card: #161b24; --code: #0b0e14; --border: #273042;
    --text: #eef2f7; --muted: #9aa6bc; --accent: #6da8ff; --green: #4ade80;
    --amber: #f5b74f; --red: #f87171;
  }
  * { box-sizing: border-box; }
  body { margin: 0; font-family: Inter, system-ui, -apple-system, sans-serif; background: var(--bg); color: var(--text); line-height: 1.55; }
  .wrap { max-width: 1280px; margin: 0 auto; padding: 18px 22px 100px; }
  .top { display: flex; justify-content: space-between; align-items: center; gap: 16px; flex-wrap: wrap; border-bottom: 1px solid var(--border); padding-bottom: 14px; margin-bottom: 18px; }
  .title { font-size: 1.05rem; font-weight: 700; }
  .sub { font-size: 0.82rem; color: var(--muted); }
  .prog { display: flex; align-items: center; gap: 12px; font-family: ui-monospace, monospace; font-size: 0.84rem; }
  .bar { width: 160px; height: 8px; background: var(--code); border: 1px solid var(--border); border-radius: 99px; overflow: hidden; }
  .bar > div { height: 100%; background: var(--green); transition: width 0.2s ease; }
  .q-card { background: var(--card); border: 1px solid var(--border); border-radius: 12px; padding: 16px 20px; margin-bottom: 16px; }
  .meta { font-family: ui-monospace, monospace; font-size: 0.74rem; color: var(--accent); margin-bottom: 6px; letter-spacing: 0.04em; }
  .q-text { font-size: 1.12rem; font-weight: 600; margin: 0 0 12px; }
  .checklist { background: var(--code); border: 1px solid var(--border); border-radius: 8px; padding: 10px 14px; font-size: 0.86rem; color: var(--muted); }
  .checklist strong { color: var(--amber); font-size: 0.76rem; text-transform: uppercase; letter-spacing: 0.05em; display: block; margin-bottom: 4px; }
  .checklist ul { margin: 0; padding-left: 18px; }
  .grid { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }
  .ans-card { background: var(--card); border: 1px solid var(--border); border-radius: 12px; padding: 16px 18px; overflow-x: auto; }
  .ans-head { display: flex; justify-content: space-between; align-items: center; border-bottom: 1px solid var(--border); padding-bottom: 8px; margin-bottom: 12px; }
  .ans-label { font-family: ui-monospace, monospace; font-weight: 700; font-size: 0.92rem; color: var(--accent); }
  .ans-words { font-family: ui-monospace, monospace; font-size: 0.74rem; color: var(--muted); }
  .md h1,.md h2,.md h3,.md h4 { margin: 0.8em 0 0.4em; font-size: 0.98rem; }
  .md p { margin: 0.45em 0; font-size: 0.91rem; }
  .md ul, .md ol { margin: 0.4em 0; padding-left: 20px; font-size: 0.9rem; }
  .md code { font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 0.83em; background: var(--code); border: 1px solid var(--border); padding: 1px 5px; border-radius: 4px; }
  .md pre { background: var(--code); border: 1px solid var(--border); border-radius: 8px; padding: 10px 12px; overflow-x: auto; margin: 8px 0; }
  .md pre code { background: none; border: none; padding: 0; font-size: 0.81rem; line-height: 1.45; }
  .md table { width: 100%; border-collapse: collapse; margin: 10px 0; font-size: 0.82rem; }
  .md th, .md td { border: 1px solid var(--border); padding: 6px 8px; text-align: left; vertical-align: top; }
  .md th { background: var(--code); color: var(--muted); }
  .dock { position: fixed; bottom: 0; left: 0; right: 0; background: rgba(15, 17, 23, 0.95); backdrop-filter: blur(10px); border-top: 1px solid var(--border); padding: 12px 22px; }
  .dock-inner { max-width: 1280px; margin: 0 auto; display: flex; align-items: center; gap: 10px; flex-wrap: wrap; }
  .note { flex: 1; min-width: 180px; background: var(--code); border: 1px solid var(--border); color: var(--text); border-radius: 8px; padding: 10px 12px; font-size: 0.86rem; }
  .btn { border: 1px solid var(--border); background: var(--card); color: var(--text); font-weight: 700; font-size: 0.88rem; padding: 10px 18px; border-radius: 9px; cursor: pointer; transition: all 0.14s ease; }
  .btn:hover { transform: translateY(-1px); border-color: var(--accent); }
  .btn-a { background: #1d4ed8; border-color: #3b82f6; }
  .btn-b { background: #6d28d9; border-color: #8b5cf6; }
  .btn-t { background: #334155; border-color: #64748b; }
  .btn-s { font-weight: 500; color: var(--muted); }
  .hint { font-size: 0.74rem; color: var(--muted); font-family: ui-monospace, monospace; }
  .done-box { text-align: center; background: var(--card); border: 1px solid var(--green); border-radius: 14px; padding: 48px 24px; margin-top: 30px; }
  .done-box h2 { color: var(--green); margin-top: 0; }
  @media (max-width: 900px) { .grid { grid-template-columns: 1fr; } }
</style>
</head>
<body>
<div class="wrap">
  <div class="top">
    <div>
      <div class="title">Blind Human Grader <span style="color:var(--muted);font-weight:500;">(Model names &amp; judge verdicts hidden)</span></div>
      <div class="sub">Rule priority: <strong>Correctness &gt; Completeness &gt; Clarity</strong> (extra length/fluff earns zero points) · Keys: <code>A</code> <code>B</code> <code>T</code> <code>S</code></div>
    </div>
    <div class="prog">
      <div class="bar"><div id="progBar" style="width:0%"></div></div>
      <span id="progText">0/30</span>
    </div>
  </div>
  <div id="app">Loading…</div>
</div>
<div class="dock" id="dock" style="display:none;">
  <div class="dock-inner">
    <input id="noteInput" class="note" type="text" placeholder="Optional short note (press Enter after clicking A/B/T or leave blank)…" />
    <button class="btn btn-a" id="btnA" type="button">A wins (A)</button>
    <button class="btn btn-t" id="btnT" type="button">Tie (T)</button>
    <button class="btn btn-b" id="btnB" type="button">B wins (B)</button>
    <button class="btn btn-s" id="btnS" type="button">Skip (S)</button>
  </div>
</div>

<script>
function esc(s) {
  return String(s).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;");
}
function inlineMd(s) {
  return esc(s)
    .replace(/`([^`]+)`/g, "<code>$1</code>")
    .replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>")
    .replace(/\*([^*\n]+)\*/g, "<em>$1</em>");
}
function renderMd(md) {
  const lines = String(md || "").replace(/\r\n/g, "\n").split("\n");
  let out = "", inCode = false, codeBuf = [], listType = null, tbl = [];
  const closeList = () => { if (listType) { out += `</${listType}>`; listType = null; } };
  const flushTable = () => {
    if (!tbl.length) return;
    const rows = tbl.filter(r => !/^[\s|\-:]+$/.test(r));
    if (rows.length) {
      out += "<table>";
      rows.forEach((r, idx) => {
        const cells = r.trim().replace(/^\||\|$/g, "").split("|").map(c => c.trim());
        const tag = idx === 0 ? "th" : "td";
        out += "<tr>" + cells.map(c => `<${tag}>${inlineMd(c)}</${tag}>`).join("") + "</tr>";
      });
      out += "</table>";
    }
    tbl = [];
  };
  for (const raw of lines) {
    if (raw.trim().startsWith("```")) {
      closeList(); flushTable();
      if (inCode) { out += `<pre><code>${esc(codeBuf.join("\n"))}</code></pre>`; codeBuf = []; inCode = false; }
      else { inCode = true; }
      continue;
    }
    if (inCode) { codeBuf.push(raw); continue; }
    if (raw.trim().startsWith("|") && raw.includes("|")) { closeList(); tbl.push(raw); continue; }
    else { flushTable(); }
    if (/^---+$/.test(raw.trim())) { closeList(); out += "<hr style='border:0;border-top:1px solid var(--border);margin:10px 0;'>"; continue; }
    const h = raw.match(/^(#{1,4})\s+(.*)/);
    if (h) { closeList(); out += `<h${h[1].length}>${inlineMd(h[2])}</h${h[1].length}>`; continue; }
    const ul = raw.match(/^\s*[-*•]\s+(.*)/);
    if (ul) { if (listType !== "ul") { closeList(); out += "<ul>"; listType = "ul"; } out += `<li>${inlineMd(ul[1])}</li>`; continue; }
    const ol = raw.match(/^\s*\d+\.\s+(.*)/);
    if (ol) { if (listType !== "ol") { closeList(); out += "<ol>"; listType = "ol"; } out += `<li>${inlineMd(ol[1])}</li>`; continue; }
    if (!raw.trim()) { closeList(); continue; }
    closeList();
    out += `<p>${inlineMd(raw)}</p>`;
  }
  closeList(); flushTable();
  if (inCode) out += `<pre><code>${esc(codeBuf.join("\n"))}</code></pre>`;
  return out;
}

let state = { total: 0, graded: 0, current: null, skipped: [] };

async function loadState() {
  const skipParam = state.skipped.length ? "?skip=" + encodeURIComponent(state.skipped.join(",")) : "";
  const res = await fetch("/api/next" + skipParam);
  const data = await res.json();
  state.total = data.total;
  state.graded = data.graded;
  state.current = data.pair;
  render();
}

function render() {
  const pct = state.total ? Math.round((state.graded / state.total) * 100) : 0;
  document.getElementById("progBar").style.width = pct + "%";
  document.getElementById("progText").textContent = `${state.graded}/${state.total}`;
  const app = document.getElementById("app");
  const dock = document.getElementById("dock");

  if (!state.current) {
    dock.style.display = "none";
    app.innerHTML = `<div class="done-box">
      <h2>All ${state.graded}/${state.total} pairs graded!</h2>
      <p style="color:var(--muted);">Saved safely to <code>data/human_grades.jsonl</code>.</p>
      <p>Go back to chat and reply <strong>"done"</strong> so I can run Day 2–3 bias tests, fixes, README update, and push to GitHub.</p>
    </div>`;
    return;
  }

  const p = state.current;
  const wcA = (p.answer_a || "").trim().split(/\s+/).filter(Boolean).length;
  const wcB = (p.answer_b || "").trim().split(/\s+/).filter(Boolean).length;
  const kp = (p.key_points || []).map(k => `<li>${esc(k)}</li>`).join("");

  app.innerHTML = `
    <div class="q-card">
      <div class="meta">PAIR ${state.graded + 1}/${state.total} · ${esc(p.pair_id)} · ${esc(p.topic || "-")} (${esc(p.difficulty || "-")})</div>
      <h2 class="q-text">${esc(p.question)}</h2>
      ${kp ? `<div class="checklist"><strong>Key Points Checklist</strong><ul>${kp}</ul></div>` : ""}
    </div>
    <div class="grid">
      <div class="ans-card">
        <div class="ans-head"><span class="ans-label">ANSWER A</span><span class="ans-words">${wcA} words</span></div>
        <div class="md">${renderMd(p.answer_a)}</div>
      </div>
      <div class="ans-card">
        <div class="ans-head"><span class="ans-label">ANSWER B</span><span class="ans-words">${wcB} words</span></div>
        <div class="md">${renderMd(p.answer_b)}</div>
      </div>
    </div>
  `;
  dock.style.display = "block";
  document.getElementById("noteInput").value = "";
  window.scrollTo({ top: 0, behavior: "smooth" });
}

async function submitVote(winner) {
  if (!state.current) return;
  const note = document.getElementById("noteInput").value.trim();
  const res = await fetch("/api/grade", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ pair_id: state.current.pair_id, winner, note }),
  });
  if (!res.ok) { alert("Failed to save grade."); return; }
  await loadState();
}

document.getElementById("btnA").onclick = () => submitVote("A");
document.getElementById("btnB").onclick = () => submitVote("B");
document.getElementById("btnT").onclick = () => submitVote("tie");
document.getElementById("btnS").onclick = () => {
  if (state.current) { state.skipped.push(state.current.pair_id); loadState(); }
};

document.addEventListener("keydown", (ev) => {
  if (document.activeElement && document.activeElement.id === "noteInput") return;
  const k = ev.key.toLowerCase();
  if (k === "a") submitVote("A");
  else if (k === "b") submitVote("B");
  else if (k === "t") submitVote("tie");
  else if (k === "s" && state.current) { state.skipped.push(state.current.pair_id); loadState(); }
});

loadState();
</script>
</body>
</html>
"""


def main() -> int:
    parser = argparse.ArgumentParser(description="Start blind side-by-side web grader UI.")
    parser.add_argument("--pairs", type=Path, default=PROJECT_ROOT / "data" / "pairs.jsonl")
    parser.add_argument("--out", type=Path, default=PROJECT_ROOT / "data" / "human_grades.jsonl")
    parser.add_argument("--port", type=int, default=8777)
    parser.add_argument("--seed", type=int, default=7)
    parser.add_argument("--no-browser", action="store_true")
    args = parser.parse_args()

    pairs = read_jsonl(args.pairs)
    rng = random.Random(args.seed)
    order = list(pairs)
    rng.shuffle(order)

    grades: dict[str, dict] = {}
    if args.out.exists():
        for row in read_jsonl(args.out):
            grades[row["pair_id"]] = row

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, fmt, *a):  # quiet logs
            pass

        def _send_json(self, code: int, payload: dict):
            raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)

        def do_GET(self):
            parsed = urlparse(self.path)
            if parsed.path in {"/", "/index.html"}:
                raw = HTML_PAGE.encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(raw)))
                self.end_headers()
                self.wfile.write(raw)
                return
            if parsed.path == "/api/next":
                skipped = set()
                if "skip=" in parsed.query:
                    from urllib.parse import parse_qs
                    vals = parse_qs(parsed.query).get("skip", [""])[0]
                    skipped = {x for x in vals.split(",") if x}
                nxt = None
                for p in order:
                    if p["pair_id"] not in grades and p["pair_id"] not in skipped:
                        # Strip model names strictly so UI stays 100% blind
                        nxt = {
                            "pair_id": p["pair_id"],
                            "question": p["question"],
                            "topic": p.get("topic", ""),
                            "difficulty": p.get("difficulty", ""),
                            "key_points": p.get("key_points", []),
                            "answer_a": p["answer_a"],
                            "answer_b": p["answer_b"],
                        }
                        break
                if nxt is None and skipped:
                    # Wrap around to skipped items if nothing else left
                    for p in order:
                        if p["pair_id"] not in grades:
                            nxt = {
                                "pair_id": p["pair_id"],
                                "question": p["question"],
                                "topic": p.get("topic", ""),
                                "difficulty": p.get("difficulty", ""),
                                "key_points": p.get("key_points", []),
                                "answer_a": p["answer_a"],
                                "answer_b": p["answer_b"],
                            }
                            break
                self._send_json(200, {"total": len(order), "graded": len(grades), "pair": nxt})
                return
            self.send_error(404)

        def do_POST(self):
            parsed = urlparse(self.path)
            if parsed.path == "/api/grade":
                length = int(self.headers.get("Content-Length", "0"))
                body = json.loads(self.rfile.read(length).decode("utf-8"))
                pid = body.get("pair_id")
                winner = body.get("winner")
                note = str(body.get("note", "")).strip()
                if winner not in {"A", "B", "tie"} or not pid:
                    self._send_json(400, {"error": "Invalid grade payload"})
                    return
                grades[pid] = {
                    "pair_id": pid,
                    "winner": winner,
                    "note": note,
                    "graded_at": datetime.now(timezone.utc).isoformat(),
                }
                write_jsonl(args.out, sorted(grades.values(), key=lambda r: r["pair_id"]))
                self._send_json(200, {"ok": True, "graded": len(grades), "total": len(order)})
                return
            self.send_error(404)

    url = f"http://127.0.0.1:{args.port}/"
    print(f"Blind web grader running at {url}  ({len(grades)}/{len(order)} already graded)")
    print("Model names & judge verdicts are strictly hidden. Press Ctrl+C to stop.")
    if not args.no_browser:
        webbrowser.open(url)
    server = HTTPServer(("127.0.0.1", args.port), Handler)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print(f"\nStopped. Saved {len(grades)}/{len(order)} grades -> {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

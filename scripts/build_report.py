#!/usr/bin/env python3
"""Day 3: Rebuild report.md from summary.json and print the exact README headline."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.io_utils import read_json, read_jsonl
from src.report import format_headline_line, render_report_markdown


def main() -> int:
    parser = argparse.ArgumentParser(description="Rebuild markdown audit report from summary.json.")
    parser.add_argument("--summary", type=Path, default=PROJECT_ROOT / "results" / "summary.json")
    parser.add_argument("--pairs", type=Path, default=PROJECT_ROOT / "data" / "pairs.jsonl")
    parser.add_argument("--report-out", type=Path, default=PROJECT_ROOT / "results" / "report.md")
    parser.add_argument("--update-readme", type=Path, default=None, help="Optional README.md to update between RESULTS markers.")
    args = parser.parse_args()

    summary = read_json(args.summary)
    pairs_by_id = {p["pair_id"]: p for p in read_jsonl(args.pairs)}
    report_md = render_report_markdown(summary, pairs_by_id)

    args.report_out.parent.mkdir(parents=True, exist_ok=True)
    args.report_out.write_text(report_md, encoding="utf-8")

    headline = format_headline_line(summary)
    print(f"Headline:\n  \"{headline}\"")
    print(f"Wrote report -> {args.report_out}")

    if args.update_readme:
        readme_text = args.update_readme.read_text(encoding="utf-8")
        block = f"<!-- RESULTS_START -->\n{report_md.strip()}\n<!-- RESULTS_END -->"
        if "<!-- RESULTS_START -->" in readme_text and "<!-- RESULTS_END -->" in readme_text:
            updated = re.sub(
                r"<!-- RESULTS_START -->[\s\S]*?<!-- RESULTS_END -->",
                lambda _: block,
                readme_text,
            )
            args.update_readme.write_text(updated, encoding="utf-8")
            print(f"Updated results section in {args.update_readme}")
        else:
            print(f"WARNING: RESULTS markers not found in {args.update_readme}; skipped README update.")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
from __future__ import annotations
import hashlib, html, json, re, sys, time, urllib.request, urllib.error
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROGRAMS = ROOT / "data" / "programs.json"
STATE = ROOT / "monitor" / "source_state.json"
REPORT = ROOT / "monitor" / "latest_report.md"
UA = "StatsLeeLab-SummerResearchTracker/1.0"
SCRIPT_STYLE = re.compile(r"<(script|style|noscript)\b[^>]*>.*?</\1>", re.I | re.S)
TAGS = re.compile(r"<[^>]+>")
SPACE = re.compile(r"\s+")

def normalize(raw: str) -> str:
    raw = SCRIPT_STYLE.sub(" ", raw)
    raw = TAGS.sub(" ", raw)
    return SPACE.sub(" ", html.unescape(raw)).strip()

def fetch(url: str) -> tuple[str, str]:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=35) as r:
        body = r.read(4_000_000)
        charset = r.headers.get_content_charset() or "utf-8"
        return r.geturl(), normalize(body.decode(charset, errors="replace"))

def sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()

def load(path: Path, default):
    return json.loads(path.read_text()) if path.exists() else default

def main() -> int:
    data = load(PROGRAMS, {})
    old = load(STATE, {"sources": {}})
    old_sources = old.get("sources", {})
    new_sources = dict(old_sources)
    changes, baselines, failures = [], [], []

    for p in data.get("programs", []):
        try:
            final_url, text = fetch(p["url"])
            current = sha(text)
            prev = old_sources.get(p["id"])
            new_sources[p["id"]] = {
                "institution": p["institution"],
                "program": p["program"],
                "url": p["url"],
                "final_url": final_url,
                "sha256": current
            }
            if prev is None:
                baselines.append(p)
            elif prev.get("sha256") != current:
                changes.append((p, prev.get("sha256",""), current))
        except Exception as exc:
            failures.append((p, str(exc)))
        time.sleep(0.35)

    if not (changes or baselines or failures):
        print("No source-page changes detected.")
        return 0

    STATE.parent.mkdir(parents=True, exist_ok=True)
    STATE.write_text(json.dumps({
        "schema_version": 1,
        "note": "Fingerprints of official source pages. Program facts require human review.",
        "sources": new_sources
    }, indent=2, ensure_ascii=False) + "\n")

    checked = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    lines = [
        "# Source monitoring report", "",
        f"Checked: **{checked}**", "",
        "This report detects source-page changes only. Review official pages before editing deadlines, funding, eligibility, or dates.", "",
        f"- Changed sources: **{len(changes)}**",
        f"- New baselines: **{len(baselines)}**",
        f"- Fetch failures: **{len(failures)}**", ""
    ]
    if changes:
        lines += ["## Changed official pages", ""]
        for p, old_hash, new_hash in changes:
            lines += [
                f"### {p['institution']} — {p['program']}",
                f"- Official page: {p['url']}",
                f"- Previous fingerprint: `{old_hash[:16]}`",
                f"- Current fingerprint: `{new_hash[:16]}`",
                "- Review: deadline, dates, eligibility, funding, housing/travel, and application status.", ""
            ]
    if baselines:
        lines += ["## Newly baselined sources", ""]
        lines += [f"- {p['institution']} — {p['program']} — {p['url']}" for p in baselines]
        lines.append("")
    if failures:
        lines += ["## Fetch failures", ""]
        lines += [f"- {p['institution']} — {p['program']}: `{err}`" for p, err in failures]
        lines.append("")
    REPORT.write_text("\n".join(lines))
    print(f"Report written: {len(changes)} changes, {len(baselines)} baselines, {len(failures)} failures.")
    return 0

if __name__ == "__main__":
    sys.exit(main())

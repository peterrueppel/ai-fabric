#!/usr/bin/env python3
"""PreToolUse-Hook: Die Agents reviewer und gate-checker schreiben nur ihren Bericht unter berichte/.

Liest das Hook-JSON von stdin. Lehnt Schreibzugriffe dieser Agents auf jede andere Datei ab.
Hauptsession und andere Agents bleiben unberührt. Schreibzugriffe über Befehle sieht der Hook nicht.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

REPORT_DIR = "berichte"
REPORTS = {
    "reviewer": ("review.md",),
    "gate-checker": ("gate.md", "gate-design.md"),
}


def project_root(cwd: Path) -> Path:
    return next((p for p in (cwd, *cwd.parents) if (p / "fabric.yaml").is_file()), cwd)


def main() -> int:
    try:
        payload = json.load(sys.stdin)
        agent = str(payload.get("agent_type") or "").rsplit(":", 1)[-1]  # mit oder ohne Plugin-Präfix
        names = REPORTS.get(agent)
        if not names:
            return 0
        target = str((payload.get("tool_input") or {}).get("file_path") or "")
        root = project_root(Path(payload.get("cwd") or ".").resolve())
    except (json.JSONDecodeError, AttributeError, OSError):
        return 0
    try:
        rel = (root / target).resolve().relative_to(root)
        allowed = len(rel.parts) >= 2 and rel.parts[0] == REPORT_DIR and rel.name in names
    except (ValueError, OSError):
        allowed = False
    if allowed:
        return 0
    print(json.dumps({"hookSpecificOutput": {
        "hookEventName": "PreToolUse",
        "permissionDecision": "deny",
        "permissionDecisionReason": (
            f"Der Agent {agent} schreibt nur seinen Bericht ({' oder '.join(names)} unter {REPORT_DIR}/). "
            f"'{target}' bleibt unverändert: den Befund in den Bericht aufnehmen, nicht selbst beheben."
        ),
    }}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Hook für das Projektprotokoll (protokolle/<Datum>.md). Liest das Hook-JSON von stdin.

UserPromptSubmit: erinnert an die Protokollpflicht und nennt Datei und Uhrzeit.
Stop:             hält einmal an (Exit 2), wenn seit der Eingabe Projektdateien geändert wurden,
                  aber kein Protokoll geschrieben wurde.
Aktiv in Fabrik-Projekten (fabric.yaml) und in Repos, die schon ein Verzeichnis protokolle/ haben.
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import tempfile
from datetime import datetime
from pathlib import Path

LOG_DIR = "protokolle"


def project_root(payload: dict) -> Path | None:
    for start in (payload.get("cwd"), os.environ.get("CLAUDE_PROJECT_DIR")):
        if start:
            path = Path(start).resolve()
            for p in (path, *path.parents):
                if (p / "fabric.yaml").is_file() or (p / LOG_DIR).is_dir():
                    return p
    return None


def state_file(payload: dict) -> Path:
    session = re.sub(r"[^A-Za-z0-9_-]", "", str(payload.get("session_id", ""))) or "unknown"
    return Path(tempfile.gettempdir()) / f"fabric-decision-log-{os.getuid() if hasattr(os, 'getuid') else 0}-{session}"


def changed_since(paths: list[Path], since: float) -> bool:
    for p in paths:
        try:
            if p.is_file() and p.stat().st_mtime >= since:
                return True
        except OSError:
            continue
    return False


def project_files(root: Path) -> list[Path]:
    """Alle nicht ignorierten Dateien ohne Protokolle. Ohne Versionsverwaltung leer: dann nur Erinnerung."""
    res = subprocess.run(
        ["git", "-C", str(root), "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
        capture_output=True,
    )
    names = [os.fsdecode(n) for n in res.stdout.split(b"\0") if n] if res.returncode == 0 else []
    return [root / n for n in names if not n.startswith(LOG_DIR + "/")]


def on_prompt(root: Path, state: Path) -> int:
    # Ein vorhandener Stand bleibt: Nach einem Abbruch gelten dessen Änderungen weiter als unprotokolliert.
    if not state.exists():
        state.touch()
    now = datetime.now()
    print(
        f"Projekt mit Protokollpflicht, es ist {now:%Y-%m-%d %H:%M}. Schritte und Entscheidungen (des Menschen und eigene) dieser "
        f"Runde vor dem Abschluss in {root / LOG_DIR / f'{now:%Y-%m-%d}.md'} protokollieren, Format im Skill "
        "fabric-process:decision-log. Reine Fragen ohne Entscheidung brauchen keinen Eintrag."
    )
    return 0


def on_stop(root: Path, state: Path, retry: bool) -> int:
    try:
        since = state.stat().st_mtime  # gleiche Uhr wie die verglichenen Dateien
    except OSError:
        return 0
    logged = changed_since(list((root / LOG_DIR).glob("*.md")), since)
    if not retry and not logged and changed_since(project_files(root), since):
        print(
            f"Projektdateien wurden geändert, aber {LOG_DIR}/ hat keinen neuen Eintrag. Jetzt gemäß "
            "fabric-process:decision-log nachtragen. Stammen die Änderungen nicht aus dieser Session, "
            "ohne Eintrag beenden.",
            file=sys.stderr,
        )
        return 2
    state.unlink(missing_ok=True)
    return 0


def main() -> int:
    try:
        payload = json.load(sys.stdin)
    except json.JSONDecodeError:
        return 0
    root = project_root(payload)
    if root is None:
        return 0
    state = state_file(payload)
    event = payload.get("hook_event_name")
    if event == "UserPromptSubmit":
        return on_prompt(root, state)
    if event == "Stop":
        return on_stop(root, state, bool(payload.get("stop_hook_active")))
    return 0


if __name__ == "__main__":
    sys.exit(main())

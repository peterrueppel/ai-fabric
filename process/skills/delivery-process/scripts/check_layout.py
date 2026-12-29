#!/usr/bin/env python3
"""Prüft das Projekt-Layout eines Fabrik-Projekts (Skill delivery-process, Abschnitt „Projekt-Layout“).

Aufruf:
  check_layout.py [projektverzeichnis]   # Abweichung -> Exit 1
  check_layout.py --hook                 # SessionStart-Hook, liest JSON von stdin, meldet nur
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path, PurePosixPath

try:
    import yaml
except ImportError as exc:  # pragma: no cover
    print(f"check_layout: benötigt pyyaml ({exc})", file=sys.stderr)
    sys.exit(0 if "--hook" in sys.argv else 1)

CODE = "umsetzung"
ENTRY = re.compile(r"backend|frontend(-[a-z0-9]+)*|systemtest")
LAYOUT = {
    CODE: ("contracts", "backend", "frontend"),
    "konzeption": ("domain", "docs", "stories", "ux"),
}


def deviations(root: Path) -> list[str]:
    errors = [
        f"FEHLER   {name}/: gehört nach {parent}/{name}/"
        for parent, names in LAYOUT.items() for name in names if (root / name).is_dir()
    ]
    try:
        config = yaml.safe_load((root / "fabric.yaml").read_text(encoding="utf-8")) or {}
        paths = {role: str(entry.get("path") or "") for role, entry in (config.get("stack") or {}).items()}
    except (OSError, UnicodeDecodeError, yaml.YAMLError, AttributeError) as exc:
        return errors + [f"FEHLER   fabric.yaml: nicht lesbar ({exc})"]
    for role, path in paths.items():
        if not ENTRY.fullmatch(str(role)):
            errors.append(f"FEHLER   fabric.yaml: stack.{role} ist kein Stack-Eintrag (backend, frontend, frontend-<name>, systemtest)")
        parts = PurePosixPath(path).parts
        if len(parts) < 2 or parts[0] != CODE or ".." in parts:
            errors.append(f"FEHLER   fabric.yaml: stack.{role}.path '{path}' liegt nicht unter {CODE}/")
    return errors


def hook_mode() -> int:
    try:
        cwd = Path(json.load(sys.stdin).get("cwd") or ".").resolve()
    except (json.JSONDecodeError, AttributeError):
        return 0
    root = next((p for p in (cwd, *cwd.parents) if (p / "fabric.yaml").is_file()), None)
    errors = deviations(root) if root else []
    if errors:
        print(
            "Das Projekt-Layout weicht vom Layout der Fabrik ab, Skills und Prüfungen finden Dateien am alten Ort nicht. "
            "Dem Menschen melden und die Umstellung vorschlagen (Skill fabric-process:delivery-process):\n"
            + "\n".join(errors)
        )
    return 0


def main(argv: list[str]) -> int:
    if "--hook" in argv:
        return hook_mode()
    root = Path(argv[0] if argv else ".").resolve()
    if not (root / "fabric.yaml").is_file():
        print(f"{root} ist kein Fabrik-Projekt (fabric.yaml fehlt).")
        return 1
    errors = deviations(root)
    print("\n".join(errors) or "Projekt-Layout ok.")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

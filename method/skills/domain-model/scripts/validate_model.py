#!/usr/bin/env python3
"""Validiert Fabric-Domänenmodelle (konzeption/domain/contexts/<ctx>/model.yaml).

Prüft zuerst gegen das JSON-Schema, dann die Querbezüge (Typen, Events,
Invarianten, Ports, Integration), die ein Schema nicht ausdrücken kann.

Aufruf:
  validate_model.py <datei-oder-verzeichnis> [...]   # Fehler -> Exit 1
  validate_model.py --hook                           # PostToolUse-Hook, liest JSON von stdin, Fehler -> Exit 2
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

try:
    import yaml
    from jsonschema import Draft202012Validator
except ImportError as exc:  # pragma: no cover
    print(f"validate_model: benötigt pyyaml und jsonschema ({exc})", file=sys.stderr)
    sys.exit(0 if "--hook" in sys.argv else 1)

SCHEMA_PATH = Path(__file__).resolve().parent.parent / "schema" / "domain-model.schema.json"
PRIMITIVES = {"string", "text", "integer", "decimal", "boolean", "date", "time", "datetime", "duration", "uuid"}
LIST_RE = re.compile(r"^list<(.+)>$")


class Report:
    def __init__(self) -> None:
        self.errors: list[str] = []
        self.warnings: list[str] = []

    def error(self, where: str, msg: str) -> None:
        self.errors.append(f"FEHLER   {where}: {msg}")

    def warn(self, where: str, msg: str) -> None:
        self.warnings.append(f"WARNUNG  {where}: {msg}")


def load(path: Path, rep: Report) -> dict | None:
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
    except yaml.YAMLError as exc:
        rep.error(str(path), f"kein gültiges YAML: {exc}")
        return None
    if not isinstance(data, dict):
        rep.error(str(path), "Wurzel muss ein Objekt sein")
        return None
    return data


def check_schema(path: Path, model: dict, rep: Report) -> bool:
    schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    ok = True
    for err in sorted(Draft202012Validator(schema).iter_errors(model), key=lambda e: list(e.path)):
        loc = "/".join(str(p) for p in err.path) or "(wurzel)"
        rep.error(f"{path}#{loc}", err.message)
        ok = False
    return ok


def check_semantics(path: Path, m: dict, rep: Report) -> None:
    where = str(path)
    ctx_dir = path.parent.name
    if ctx_dir.lower() != m["context"].lower():
        rep.warn(where, f"Verzeichnis '{ctx_dir}' passt nicht zum Kontextnamen '{m['context']}'")

    # --- Typnamen sammeln, Eindeutigkeit prüfen -------------------------------
    types: dict[str, str] = {}

    def declare(name: str, kind: str) -> None:
        if name in types:
            rep.error(where, f"Name '{name}' doppelt vergeben ({types[name]} und {kind})")
        types[name] = kind

    for e in m.get("enums", []):
        declare(e["name"], "Enum")
    for vo in m.get("valueObjects", []):
        declare(vo["name"], "ValueObject")
    for rm in m.get("readModels", []):
        declare(rm["name"], "ReadModel")
    for agg in m["aggregates"]:
        declare(agg["name"], "Aggregate")
        declare(agg["identity"]["name"], "Identity")
        for ent in agg.get("entities", []):
            declare(ent["name"], "Entity")
            declare(ent["identity"]["name"], "Identity")

    def check_type(t: str, loc: str) -> None:
        inner = LIST_RE.match(t)
        base = inner.group(1) if inner else t
        if base in PRIMITIVES:
            return
        kind = types.get(base)
        if kind is None:
            rep.error(loc, f"unbekannter Typ '{base}'")
        elif kind == "Aggregate":
            rep.error(loc, f"'{base}' ist ein Aggregat: Aggregate nur über ihre Identity referenzieren")

    def check_attrs(attrs: list[dict], loc: str) -> None:
        seen = set()
        for a in attrs or []:
            if a["name"] in seen:
                rep.error(loc, f"Attribut '{a['name']}' doppelt")
            seen.add(a["name"])
            check_type(a["type"], f"{loc}.{a['name']}")

    for vo in m.get("valueObjects", []):
        check_attrs(vo["attributes"], f"{where}#valueObjects/{vo['name']}")
    for rm in m.get("readModels", []):
        check_attrs(rm["attributes"], f"{where}#readModels/{rm['name']}")

    # --- Aggregate ------------------------------------------------------------
    commands: dict[str, str] = {}
    events: dict[str, str] = {}
    for agg in m["aggregates"]:
        aloc = f"{where}#aggregates/{agg['name']}"
        check_attrs(agg.get("attributes", []), aloc)
        for ent in agg.get("entities", []):
            check_attrs(ent.get("attributes", []), f"{aloc}/entities/{ent['name']}")

        inv_ids = [i["id"] for i in agg.get("invariants", [])]
        if len(inv_ids) != len(set(inv_ids)):
            rep.error(aloc, "Invarianten-IDs doppelt")
        agg_events = {e["name"] for e in agg.get("events", [])}
        for ev in agg.get("events", []):
            if ev["name"] in events:
                rep.error(aloc, f"Event '{ev['name']}' doppelt im Kontext")
            events[ev["name"]] = agg["name"]
            check_attrs(ev.get("attributes", []), f"{aloc}/events/{ev['name']}")

        cmds = agg.get("commands", [])
        if not cmds:
            rep.warn(aloc, "Aggregat ohne Commands: ist es wirklich ein Aggregat (oder ein Read Model)?")
        if cmds and not any(c.get("creates") for c in cmds):
            rep.warn(aloc, "kein Command mit 'creates: true': wie entsteht das Aggregat?")
        used_invs: set[str] = set()
        for c in cmds:
            cloc = f"{aloc}/commands/{c['name']}"
            if c["name"] in commands:
                rep.error(cloc, f"Command-Name doppelt im Kontext (auch in {commands[c['name']]})")
            commands[c["name"]] = agg["name"]
            check_attrs(c.get("params", []), cloc)
            if "returns" in c:
                check_type(c["returns"], f"{cloc}.returns")
            for inv in c.get("checks", []):
                if inv not in inv_ids:
                    rep.error(cloc, f"prüft unbekannte Invariante '{inv}'")
                used_invs.add(inv)
            for ev in c.get("emits", []):
                if ev not in agg_events:
                    rep.error(cloc, f"emittiert '{ev}', das nicht als Event dieses Aggregats definiert ist")
            if not c.get("emits"):
                rep.warn(cloc, "emittiert kein Event")
            tgt = c.get("target")
            if tgt and tgt not in {e["name"] for e in agg.get("entities", [])}:
                rep.error(cloc, f"target '{tgt}' ist keine Entity dieses Aggregats")
        for inv in set(inv_ids) - used_invs:
            rep.warn(aloc, f"Invariante {inv} wird von keinem Command geprüft")

    # --- Queries ----------------------------------------------------------------
    queries = {}
    for q in m.get("queries", []):
        qloc = f"{where}#queries/{q['name']}"
        if q["name"] in queries or q["name"] in commands:
            rep.error(qloc, "Name doppelt (Commands und Queries teilen einen Namensraum)")
        queries[q["name"]] = q
        check_attrs(q.get("params", []), qloc)
        check_type(q["returns"], f"{qloc}.returns")

    for ds in m.get("domainServices", []):
        for u in ds.get("usedBy", []):
            if u not in commands:
                rep.error(f"{where}#domainServices/{ds['name']}", f"usedBy '{u}' ist kein Command")

    # --- Ports ------------------------------------------------------------------
    ports = m.get("ports", {})
    exposed: set[str] = set()
    for p in ports.get("driving", []):
        for op in p["operations"]:
            if op not in commands and op not in queries:
                rep.error(f"{where}#ports/driving/{p['name']}", f"Operation '{op}' ist weder Command noch Query")
            exposed.add(op)
    for op in (set(commands) | set(queries)) - exposed:
        rep.warn(where, f"'{op}' wird von keinem Driving Port angeboten")
    repos = set()
    for p in ports.get("driven", []):
        ploc = f"{where}#ports/driven/{p['name']}"
        if p["kind"] == "repository":
            if "aggregate" not in p:
                rep.error(ploc, "Repository braucht 'aggregate'")
            elif p["aggregate"] not in {a["name"] for a in m["aggregates"]}:
                rep.error(ploc, f"aggregate '{p['aggregate']}' existiert nicht")
            else:
                repos.add(p["aggregate"])
        if p["kind"] == "gateway" and "externalSystems" not in p:
            rep.warn(ploc, "Gateway ohne 'externalSystems': Das Kontextdiagramm zeigt den Portnamen statt des Fremdsystems")
        if p["kind"] != "gateway" and "externalSystems" in p:
            rep.error(ploc, "'externalSystems' ist nur bei kind=gateway erlaubt")
        for op in p.get("operations", []):
            check_attrs(op.get("params", []), f"{ploc}/{op['name']}")
            if "returns" in op:
                check_type(op["returns"], f"{ploc}/{op['name']}.returns")
    for a in m["aggregates"]:
        if a["name"] not in repos:
            rep.warn(where, f"kein Repository (Driven Port) für Aggregat '{a['name']}'")

    # --- Integration ------------------------------------------------------------
    integ = m.get("integration", {})
    for ev in integ.get("publishes", []):
        if ev not in events:
            rep.error(f"{where}#integration/publishes", f"'{ev}' ist kein Event dieses Kontexts")
    if integ.get("publishes") and not any(p["kind"] == "publisher" for p in ports.get("driven", [])):
        rep.warn(where, "Events werden veröffentlicht, aber es gibt keinen Driven Port vom Typ 'publisher'")
    for c in integ.get("consumes", []):
        if c["triggers"] not in commands:
            rep.error(f"{where}#integration/consumes", f"triggers '{c['triggers']}' ist kein Command")
        if c["context"] == m["context"]:
            rep.error(f"{where}#integration/consumes", "ein Kontext konsumiert keine eigenen Events über Integration")


def check_cross_context(models: dict[str, tuple[Path, dict]], rep: Report) -> None:
    published = {name: set(m.get("integration", {}).get("publishes", [])) for name, (_, m) in models.items()}
    for name, (path, m) in models.items():
        for c in m.get("integration", {}).get("consumes", []):
            if c["context"] not in models:
                rep.warn(str(path), f"konsumiert aus unbekanntem Kontext '{c['context']}' (Modell nicht gefunden)")
            elif c["event"] not in published[c["context"]]:
                rep.error(str(path), f"konsumiert '{c['context']}.{c['event']}', das dort nicht unter integration.publishes steht")


def collect(paths: list[Path]) -> list[Path]:
    files: list[Path] = []
    for p in paths:
        if p.is_dir():
            files.extend(sorted(p.rglob("model.yaml")))
        elif p.exists():
            files.append(p)
    return files


def validate(files: list[Path]) -> Report:
    rep = Report()
    models: dict[str, tuple[Path, dict]] = {}
    for f in files:
        m = load(f, rep)
        if m is None or not check_schema(f, m, rep):
            continue
        check_semantics(f, m, rep)
        models[m["context"]] = (f, m)
    if len(models) > 1:
        check_cross_context(models, rep)
    return rep


def hook_mode() -> int:
    try:
        payload = json.load(sys.stdin)
    except json.JSONDecodeError:
        return 0
    fp = (payload.get("tool_input") or {}).get("file_path", "")
    path = Path(fp)
    if path.name != "model.yaml" or path.parent.parent.name != "contexts":
        return 0
    domain_contexts = path.parent.parent
    rep = validate(collect([domain_contexts]))
    if rep.errors:
        print("Domänenmodell ungültig, bitte korrigieren:\n" + "\n".join(rep.errors + rep.warnings), file=sys.stderr)
        return 2
    return 0


def main(argv: list[str]) -> int:
    if "--hook" in argv:
        return hook_mode()
    if not argv:
        print(__doc__)
        return 1
    files = collect([Path(a) for a in argv])
    if not files:
        print("Keine model.yaml gefunden.")
        return 1
    rep = validate(files)
    for line in rep.errors + rep.warnings:
        print(line)
    print(f"\n{len(files)} Modell(e) geprüft: {len(rep.errors)} Fehler, {len(rep.warnings)} Warnungen")
    return 1 if rep.errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

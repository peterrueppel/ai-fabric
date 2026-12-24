#!/usr/bin/env python3
"""Erzeugt die Architekturdokumentation eines Fabrik-Projekts aus fabric.yaml und den Domänenmodellen.

Aufruf:
  generate_docs.py [projektverzeichnis]           # schreibt konzeption/docs/architektur/
  generate_docs.py --check [projektverzeichnis]   # schreibt nichts, veraltet -> Exit 1
  generate_docs.py --hook                         # PostToolUse-Hook, liest JSON von stdin
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

try:
    import yaml
except ImportError as exc:  # pragma: no cover
    print(f"generate_docs: benötigt pyyaml ({exc})", file=sys.stderr)
    sys.exit(0 if "--hook" in sys.argv else 1)

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "domain-model" / "scripts"))
from validate_model import LIST_RE, collect, validate  # noqa: E402

DOCS = Path("konzeption/docs/architektur")
CONTEXT_FILE = "kontextdiagramm.md"
LEVEL0_FILE = "bausteinsicht-ebene-0.md"
BLOCKS = "bausteine"
MARKER_START = "<!-- Erzeugt aus fabric.yaml und "  # erkennt auch Dateien mit älterem Vermerk
MARKER = MARKER_START + "umsetzung/domain/contexts/ (Skill architecture-docs). Nicht von Hand ändern. -->"


class DocsError(Exception):
    pass


# --- Hilfen -----------------------------------------------------------------

def one_line(text: object) -> str:
    return " ".join(str(text or "").split())


def cell(text: object) -> str:
    return one_line(text).replace("|", "\\|").replace("<", "&lt;")


def label(text: object) -> str:
    """Text innerhalb von Anführungszeichen in einem Mermaid-Diagramm."""
    return one_line(text).replace("&", "#amp;").replace('"', "#quot;").replace("<", "#lt;").replace(">", "#gt;")


def unique(items) -> list:
    return list(dict.fromkeys(items))


def table(head: list[str], rows: list[list[str]]) -> list[str]:
    if not rows:
        return ["Keine.", ""]
    return [
        "| " + " | ".join(head) + " |",
        "|" + "---|" * len(head),
        *("| " + " | ".join(r) + " |" for r in rows),
        "",
    ]


def code(text: str) -> str:
    return f"`{text}`" if text else ""


def codes(names) -> str:
    return ", ".join(code(n) for n in names)


def base_type(t: str) -> tuple[str, bool]:
    """Grundtyp und ob es eine Liste ist."""
    m = LIST_RE.match(t)
    return (m.group(1), True) if m else (t, False)


def signature(params: list[dict] | None) -> str:
    return codes(f"{p['name']}: {p['type']}{'' if p.get('required', True) else ' (optional)'}" for p in params or [])


class Ids:
    """Vergibt je Element eine gültige Knoten-ID, unabhängig von Schreibweise und reservierten Wörtern."""

    def __init__(self) -> None:
        self._ids: dict[tuple[str, str], str] = {}
        self._count: dict[str, int] = {}

    def __call__(self, kind: str, name: str) -> str:
        if (kind, name) not in self._ids:
            self._count[kind] = self._count.get(kind, 0) + 1
            self._ids[kind, name] = f"{kind}{self._count[kind]}"
        return self._ids[kind, name]


# --- Sicht auf die Modelle ----------------------------------------------------

def ports(m: dict, side: str) -> list[dict]:
    return m.get("ports", {}).get(side, [])


def consumes(m: dict) -> list[dict]:
    return m.get("integration", {}).get("consumes", [])


def actors(port: dict) -> list[str]:
    """Menschliche Akteure eines Driving Ports; 'system' ist keiner."""
    names = [a.strip() for a in port.get("actor", "").split(",")]
    return [a for a in names if a and a.lower() != "system"]


def gateways(m: dict) -> list[dict]:
    return [p for p in ports(m, "driven") if p["kind"] == "gateway"]


def external_systems(port: dict) -> list[str]:
    return port.get("externalSystems") or [port["name"]]


def flows(models: dict[str, dict]) -> dict[tuple[str, str], list[str]]:
    """(Upstream, Downstream) -> ausgetauschte Events."""
    result: dict[tuple[str, str], list[str]] = {}
    for m in models.values():
        for c in consumes(m):
            events = result.setdefault((c["context"], m["context"]), [])
            if c["event"] not in events:
                events.append(c["event"])
    return result


# --- Dokumente ----------------------------------------------------------------

def page(title: str, *body: list[str]) -> str:
    lines = [MARKER, "", f"# {title}", ""]
    for part in body:
        lines += part
    return "\n".join(lines).rstrip() + "\n"


def diagram(lines: list[str]) -> list[str]:
    return ["```mermaid", *lines, "```", ""]


STYLES = [
    "    classDef person fill:#08427b,stroke:#052e56,color:#fff",
    "    classDef baustein fill:#1168bd,stroke:#0b4884,color:#fff",
    "    classDef extern fill:#6b6b6b,stroke:#4a4a4a,color:#fff",
]


def context_view(project: dict, models: dict[str, dict]) -> str:
    ids = Ids()
    who: dict[str, list[tuple[str, dict]]] = {}
    ext: dict[str, list[tuple[str, dict]]] = {}
    for m in models.values():
        for p in ports(m, "driving"):
            for a in actors(p):
                who.setdefault(a, []).append((m["context"], p))
        for p in gateways(m):
            for s in external_systems(p):
                ext.setdefault(s, []).append((m["context"], p))

    name = project.get("name", "System")
    d = ["flowchart LR"]
    d += [f'    {ids("A", a)}(["{label(a)}"]):::person' for a in who]
    d.append(f'    S["{label(name)}"]:::baustein')
    d += [f'    {ids("X", s)}["{label(s)}"]:::extern' for s in ext]
    for a, uses in who.items():
        d.append(f'    {ids("A", a)} -- "{"<br/>".join(unique(label(p["name"]) for _, p in uses))}" --> S')
    for s, uses in ext.items():
        d.append(f'    S -- "{"<br/>".join(unique(label(p["name"]) for _, p in uses))}" --> {ids("X", s)}')
    d += STYLES

    return page(
        f"Kontextdiagramm: {name}",
        [one_line(project.get("description")), ""] if project.get("description") else [],
        ["Das System als Ganzes mit seinen Akteuren und den externen Systemen. "
         "Die Pfeile nennen die Ports, über die der Austausch läuft.", ""],
        diagram(d),
        ["## Akteure", ""],
        table(["Akteur", "nutzt Port", "Kontext"],
              [[cell(a), code(p["name"]), block_link(c, "")] for a, uses in who.items() for c, p in uses]),
        ["## Externe Systeme", ""],
        table(["Externes System", "angebunden über Port", "Kontext", "Zweck"],
              [[cell(s), code(p["name"]), block_link(c, ""), cell(p.get("description"))]
               for s, uses in ext.items() for c, p in uses]),
    )


def slug(context: str) -> str:
    return context.lower()


def block_link(context: str, prefix: str) -> str:
    return f"[{context}]({prefix}{BLOCKS}/{slug(context)}.md)"


def level0_view(project: dict, models: dict[str, dict]) -> str:
    ids = Ids()
    name = project.get("name", "System")
    who = unique(a for m in models.values() for p in ports(m, "driving") for a in actors(p))
    ext = unique(s for m in models.values() for p in gateways(m) for s in external_systems(p))
    streams = flows(models)
    unknown = unique(up for up, _ in streams if up not in models)

    d = ["flowchart TB"]
    d += [f'    {ids("A", a)}(["{label(a)}"]):::person' for a in who]
    d.append(f'    subgraph S["{label(name)}"]')
    for c, m in models.items():
        kind = f'<br/>({m["classification"]})' if m.get("classification") else ""
        d.append(f'        {ids("C", c)}["{label(c)}{kind}"]:::baustein')
    d.append("    end")
    d += [f'    {ids("C", c)}["{label(c)}<br/>(kein Modell)"]:::extern' for c in unknown]
    d += [f'    {ids("X", s)}["{label(s)}"]:::extern' for s in ext]
    for c, m in models.items():
        for a in unique(a for p in ports(m, "driving") for a in actors(p)):
            d.append(f'    {ids("A", a)} --> {ids("C", c)}')
    for (up, down), events in streams.items():
        d.append(f'    {ids("C", up)} -- "{"<br/>".join(events)}" --> {ids("C", down)}')
    for c, m in models.items():
        for s in unique(s for p in gateways(m) for s in external_systems(p)):
            d.append(f'    {ids("C", c)} --> {ids("X", s)}')
    d += STYLES

    return page(
        f"Bausteinsicht Ebene 0: {name}",
        ["Die Bausteine der obersten Ebene sind die Bounded Contexts. Pfeile zwischen ihnen nennen die "
         "ausgetauschten Events, die Pfeilrichtung geht vom veröffentlichenden zum konsumierenden Kontext. "
         "Die Muster der Beziehungen stehen in der [Context Map](../../../umsetzung/domain/context-map.md).", ""],
        diagram(d),
        ["## Bausteine", ""],
        table(["Baustein", "Klassifikation", "Verantwortung", "Driving Ports", "Driven Ports"],
              [[block_link(c, ""), m.get("classification", ""), cell(m.get("description")),
                codes(p["name"] for p in ports(m, "driving")), codes(p["name"] for p in ports(m, "driven"))]
               for c, m in models.items()]),
        ["## Beziehungen", ""],
        table(["Von", "Nach", "Events"],
              [[up, down, codes(events)] for (up, down), events in streams.items()]),
    )


def member_type(t: str) -> str:
    base, many = base_type(t)
    return f"list~{base}~" if many else base


def class_block(cid: str, name: str, stereotype: str, members: list[str]) -> list[str]:
    return [f'        class {cid}["{label(name)}"] {{', f"            <<{stereotype}>>",
            *(f"            {x}" for x in members), "        }"]


def attribute_members(attrs: list[dict] | None) -> list[str]:
    return [f"{a['name']} : {member_type(a['type'])}{'' if a.get('required', True) else ' [0..1]'}" for a in attrs or []]


def method_member(name: str, returns: str | None) -> str:
    return f"{name}()" + (f" {member_type(returns)}" if returns else "")


def core_value_objects(m: dict) -> dict[str, dict]:
    """Value Objects, die (auch mittelbar) zu Aggregaten oder Entities gehören, nicht nur zu Events oder Ports."""
    known = {v["name"]: v for v in m.get("valueObjects", [])}
    todo = [x for a in m["aggregates"] for part in (a, *a.get("entities", [])) for x in part.get("attributes", [])]
    found = set()
    while todo:
        name = base_type(todo.pop()["type"])[0]
        if name in known and name not in found:
            found.add(name)
            todo += known[name]["attributes"]
    return {n: v for n, v in known.items() if n in found}


def class_diagram(m: dict) -> list[str]:
    ids = Ids()
    aggregates = m["aggregates"]
    value_objects = core_value_objects(m)
    queries = {q["name"]: q for q in m.get("queries", [])}
    commands = {c["name"]: (a["name"], c) for a in aggregates for c in a.get("commands", [])}
    owner_by_identity = {a["identity"]["name"]: a["name"] for a in aggregates}

    driving, core, driven, relations = [], [], [], []

    def relate(cid: str, attrs: list[dict] | None, aggregate: str | None) -> None:
        for name, many in unique(base_type(a["type"]) for a in attrs or []):
            if name in value_objects:
                many_mark = '"*" ' if many else ""
                relations.append(f'    {cid} *-- {many_mark}{ids("V", name)}')
            elif aggregate and owner_by_identity.get(name, aggregate) != aggregate:
                relations.append(f'    {cid} ..> {ids("K", owner_by_identity[name])} : {name}')

    for a in aggregates:
        cid = ids("K", a["name"])
        core += class_block(cid, a["name"], "Aggregate Root", [
            f"id : {a['identity']['name']}", *attribute_members(a.get("attributes")),
            *(method_member(c["name"], c.get("returns")) for c in a.get("commands", []))])
        relate(cid, a.get("attributes"), a["name"])
        for e in a.get("entities", []):
            eid = ids("E", e["name"])
            core += class_block(eid, e["name"], "Entity",
                                [f"id : {e['identity']['name']}", *attribute_members(e.get("attributes"))])
            relations.append(f"    {cid} *-- {eid}")
            relate(eid, e.get("attributes"), a["name"])
    for v in value_objects.values():
        core += class_block(ids("V", v["name"]), v["name"], "Value Object", attribute_members(v["attributes"]))
        relate(ids("V", v["name"]), v["attributes"], None)
    for s in m.get("domainServices", []):
        core += class_block(ids("S", s["name"]), s["name"], "Domain Service", [])
        for name in unique(commands[c][0] for c in s.get("usedBy", [])):
            relations.append(f'    {ids("K", name)} ..> {ids("S", s["name"])}')

    for p in ports(m, "driving"):
        pid = ids("P", p["name"])
        ops = [method_member(o, (queries.get(o) or commands[o][1]).get("returns")) for o in p["operations"]]
        driving += class_block(pid, p["name"], "Driving Port", ops)
        for name in unique(commands[o][0] for o in p["operations"] if o in commands):
            relations.append(f'    {pid} ..> {ids("K", name)}')
    for p in ports(m, "driven"):
        pid = ids("D", p["name"])
        ops = [method_member(o["name"], o.get("returns")) for o in p.get("operations", [])]
        driven += class_block(pid, p["name"], f"Driven Port, {p['kind']}", ops)
        if p["kind"] == "repository":
            relations.append(f'    {ids("K", p["aggregate"])} <.. {pid}')

    d = ['%%{init: {"class": {"hideEmptyMembersBox": true}}}%%', "classDiagram", "    direction LR"]
    for title, block in (("DrivingPorts", driving), ("Kernklassen", core), ("DrivenPorts", driven)):
        if block:
            d += [f"    namespace {title} {{", *block, "    }"]
    return d + unique(relations)


def block_view(m: dict) -> str:
    c = m["context"]
    queries = {q["name"]: q for q in m.get("queries", [])}
    commands = {x["name"]: x for a in m["aggregates"] for x in a.get("commands", [])}
    triggers: dict[str, list[str]] = {}
    for x in consumes(m):
        triggers.setdefault(x["triggers"], []).append(f"{x['context']}.{x['event']}")

    driving = []
    for p in ports(m, "driving"):
        for o in p["operations"]:
            op = commands.get(o) or queries[o]
            driving.append([code(p["name"]), cell(p.get("actor")), code(o), "Command" if o in commands else "Query",
                            signature(op.get("params")), code(op.get("returns", "")), codes(op.get("failsWith", [])),
                            codes(unique(triggers.get(o, [])))])

    driven = []
    publishes = m.get("integration", {}).get("publishes", [])
    for p in ports(m, "driven"):
        purpose = cell(p.get("description"))
        if p["kind"] == "repository":
            purpose = purpose or f"Bestand von {code(p['aggregate'])}"
        elif p["kind"] == "publisher":
            purpose = " ".join(x for x in (purpose, f"Veröffentlicht: {codes(publishes)}" if publishes else "") if x)
        elif p.get("externalSystems"):
            purpose = f"{purpose} (extern: {cell(', '.join(p['externalSystems']))})".strip()
        for i, o in enumerate(p.get("operations") or [{}]):
            driven.append([code(p["name"]), p["kind"], code(o.get("name", "")), signature(o.get("params")),
                           code(o.get("returns", "")), purpose if i == 0 else ""])

    classes = []
    for a in m["aggregates"]:
        classes.append([code(a["name"]), "Aggregate Root", cell(a.get("description"))])
        classes += [[code(e["name"]), f"Entity in {code(a['name'])}", cell(e.get("description"))]
                    for e in a.get("entities", [])]
    core = core_value_objects(m)
    classes += [[code(v["name"]), "Value Object" + ("" if v["name"] in core else " (nur in Events oder Ports)"),
                 cell(v.get("description"))] for v in m.get("valueObjects", [])]
    classes += [[code(s["name"]), "Domain Service", cell(s["description"])] for s in m.get("domainServices", [])]

    enums = [[code(e["name"]), codes(e["values"])] for e in m.get("enums", [])]
    return page(
        f"Bausteinsicht {c}",
        [one_line(m.get("description")), ""] if m.get("description") else [],
        [f"Übergeordnet: [Bausteinsicht Ebene 0](../{LEVEL0_FILE})", ""],
        diagram(class_diagram(m)),
        ["Ausgefüllte Raute: Bestandteil. Gestrichelter Pfeil: nutzt oder verweist über die Identity. "
         "Parameter und Fehler der Operationen sowie Value Objects, die nur in Events oder Ports vorkommen, "
         "stehen in den Tabellen.", ""],
        ["## Kernklassen", ""], table(["Klasse", "Art", "Beschreibung"], classes),
        ["## Aufzählungen", "", *table(["Name", "Werte"], enums)] if enums else [],
        ["## Driving Ports", ""],
        table(["Port", "Akteur", "Operation", "Art", "Parameter", "Ergebnis", "Fehler", "ausgelöst durch"], driving),
        ["## Driven Ports", "", "Repositories bieten zusätzlich die Standardoperationen zum Laden und Speichern.", ""],
        table(["Port", "Art", "Operation", "Parameter", "Ergebnis", "Zweck"], driven),
    )


def index(project: dict, models: dict[str, dict]) -> str:
    return page(
        f"Architektur: {project.get('name', 'System')}",
        [f"- [Kontextdiagramm]({CONTEXT_FILE}): Akteure und externe Systeme",
         f"- [Bausteinsicht Ebene 0]({LEVEL0_FILE}): Bounded Contexts und ihre Beziehungen",
         "- Bausteinsicht je Bounded Context: Kernklassen und Ports",
         *(f"  - {block_link(c, '')}" for c in models)],
    )


# --- Ablauf -------------------------------------------------------------------

def render(root: Path) -> dict[Path, str]:
    files = collect([root / "umsetzung" / "domain" / "contexts"])
    if not files:
        raise DocsError("keine Modelle unter umsetzung/domain/contexts")
    errors = validate(files).errors
    if errors:
        raise DocsError("Modelle ungültig, zuerst korrigieren:\n" + "\n".join(errors))
    models = {m["context"]: m for m in (yaml.safe_load(f.read_text(encoding="utf-8")) for f in files)}
    try:
        project = (yaml.safe_load((root / "fabric.yaml").read_text(encoding="utf-8")) or {}).get("project") or {}
    except (yaml.YAMLError, AttributeError) as exc:
        raise DocsError(f"fabric.yaml nicht lesbar: {exc}") from exc
    docs = {
        DOCS / "README.md": index(project, models),
        DOCS / CONTEXT_FILE: context_view(project, models),
        DOCS / LEVEL0_FILE: level0_view(project, models),
    }
    docs.update({DOCS / BLOCKS / f"{slug(c)}.md": block_view(m) for c, m in models.items()})
    return docs


def is_generated(path: Path) -> bool:
    return path.read_text(encoding="utf-8", errors="replace").startswith(MARKER_START)


def differences(root: Path, docs: dict[Path, str]) -> tuple[list[Path], list[Path]]:
    """Zu schreibende und zu löschende Dateien. Von Hand angelegte Dateien werden nie angetastet."""
    write = []
    for rel, text in docs.items():
        path = root / rel
        if path.exists():
            if not is_generated(path):
                raise DocsError(f"{rel} wurde von Hand angelegt und wird nicht überschrieben, bitte umbenennen")
            if path.read_text(encoding="utf-8") == text:
                continue
        write.append(rel)
    existing = (p.relative_to(root) for p in sorted((root / DOCS / BLOCKS).glob("*.md")))
    return write, [rel for rel in existing if rel not in docs and is_generated(root / rel)]


def update(root: Path) -> list[str]:
    docs = render(root)
    write, remove = differences(root, docs)
    for rel in write:
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        (root / rel).write_text(docs[rel], encoding="utf-8")
    for rel in remove:
        (root / rel).unlink()
    return [f"geschrieben: {r}" for r in write] + [f"entfernt: {r}" for r in remove]


def hook_mode() -> int:
    try:
        payload = json.load(sys.stdin)
    except json.JSONDecodeError:
        return 0
    fp = (payload.get("tool_input") or {}).get("file_path", "")
    if not fp:
        return 0
    path = Path(fp).resolve()
    root = next((p for p in path.parents if (p / "fabric.yaml").is_file()), None)
    if root is None:
        return 0
    rel = path.relative_to(root).as_posix()
    if rel != "fabric.yaml" and not re.fullmatch(r"umsetzung/domain/contexts/[^/]+/model\.yaml", rel):
        return 0
    try:
        changes = update(root)
    except DocsError as exc:
        # Modellfehler meldet schon der Validator; im Gerüst fehlen Modelle noch.
        if "von Hand" not in str(exc):
            return 0
        print(f"Architekturdokumentation nicht aktualisiert: {exc}", file=sys.stderr)
        return 2
    if changes:
        print(json.dumps({"hookSpecificOutput": {
            "hookEventName": "PostToolUse",
            "additionalContext": "Architekturdokumentation aus dem Modell aktualisiert:\n" + "\n".join(changes),
        }}, ensure_ascii=False))
    return 0


def main(argv: list[str]) -> int:
    if "--hook" in argv:
        return hook_mode()
    check = "--check" in argv
    args = [a for a in argv if a != "--check"]
    root = Path(args[0] if args else ".").resolve()
    if not (root / "fabric.yaml").is_file():
        print(f"{root} ist kein Fabrik-Projekt (fabric.yaml fehlt).")
        return 1
    try:
        if check:
            write, remove = differences(root, render(root))
            for rel in write:
                print(f"FEHLER   {rel}: fehlt oder ist veraltet")
            for rel in remove:
                print(f"FEHLER   {rel}: Kontext existiert nicht mehr")
            print("Architekturdokumentation " + ("veraltet, generate_docs.py ausführen" if write or remove else "aktuell"))
            return 1 if write or remove else 0
        changes = update(root)
    except DocsError as exc:
        print(f"FEHLER   {exc}")
        return 1
    print("\n".join(changes) or "Architekturdokumentation ist aktuell.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

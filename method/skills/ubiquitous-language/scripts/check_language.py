#!/usr/bin/env python3
"""Prüft ein Fabrik-Projekt gegen seine Ubiquitous Language (konzeption/domain/glossary.md).

Aufruf:
  check_language.py [projektverzeichnis]   # Fehler -> Exit 1
  check_language.py --hook                 # PostToolUse-Hook, liest JSON von stdin, Fehler -> Exit 2
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
import unicodedata
from dataclasses import dataclass, field
from fnmatch import fnmatchcase
from pathlib import Path

try:
    import yaml
except ImportError as exc:  # pragma: no cover
    print(f"check_language: benötigt pyyaml ({exc})", file=sys.stderr)
    sys.exit(0 if "--hook" in sys.argv else 1)

GLOSSARY = Path("konzeption/domain/glossary.md")
UNCHECKED_DIRS = ("protokolle", "berichte")  # zitieren verworfene Begriffe: Protokolle bleiben unverändert, Berichte nennen Befunde
UMLAUTS = str.maketrans({"ä": "ae", "ö": "oe", "ü": "ue", "Ä": "Ae", "Ö": "Oe", "Ü": "Ue", "ß": "ss"})
WORD_RE = re.compile(r"[A-Z]+(?![a-z])|[A-Z]?[a-z]+|[0-9]+")
PATTERN_RE = re.compile(r"\*?(?:[A-Z]+(?![a-z])|[A-Z]?[a-z]+|[0-9]+)\*?")
EXCEPTION_RE = re.compile(r"ubiquitous-language:\s*erlaubt\s*\(\s*[^)\s][^)]*\)")
MAX_BYTES = 1_000_000


def ascii_form(text: str) -> str:
    return unicodedata.normalize("NFC", text).translate(UMLAUTS)


def words(text: str) -> list[str]:
    return [w.lower() for w in WORD_RE.findall(ascii_form(text))]


def without_parens(text: str) -> str:
    return re.sub(r"\([^)]*\)", "", text)


def term_key(text: str) -> str:
    """'Vorstellung (Programm)' und 'Geschlossene Veranstaltung' -> vergleichbarer Schlüssel."""
    return "".join(words(without_parens(text)))


def split_list(cell: str) -> list[str]:
    return [p.strip() for p in cell.split(",") if p.strip()]


def contexts_of(cell: str) -> set[str]:
    return {term_key(c) for c in split_list(cell)}


@dataclass
class Ban:
    label: str
    pattern: list[str]
    contexts: set[str]  # leer = alle
    instead: str
    line: int

    def applies_to(self, ctx: str | None) -> bool:
        return not self.contexts or ctx in self.contexts

    def hits(self, tokens: list[str]) -> bool:
        n = len(self.pattern)
        return any(
            all(fnmatchcase(t, p) for t, p in zip(tokens[i:i + n], self.pattern))
            for i in range(len(tokens) - n + 1)
        )


@dataclass
class Glossary:
    terms: list[tuple[str, set[str], int]] = field(default_factory=list)  # Begriff, Kontexte, Zeile
    actors: set[str] = field(default_factory=set)
    bans: list[Ban] = field(default_factory=list)
    has_ban_table: bool = False
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    def has(self, name: str, ctx: str) -> bool:
        return any(term_key(t) == term_key(name) and ctx in ctxs for t, ctxs, _ in self.terms)


def read_glossary(root: Path) -> Glossary:
    g = Glossary()
    path = root / GLOSSARY
    if not path.exists():
        g.errors.append(f"FEHLER   {GLOSSARY}: fehlt")
        return g
    header: list[str] | None = None
    for no, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.lstrip().startswith("|"):
            header = None
            continue
        cells = [c.strip() for c in re.split(r"(?<!\\)\|", line.strip().removesuffix("|")[1:])]
        if header is None:
            header = [c.lower() for c in cells]
            g.has_ban_table |= header[0] == "verboten"
            continue
        if all(re.fullmatch(r":?-+:?", c) for c in cells):
            continue
        row = dict(zip(header, cells))
        where = f"{GLOSSARY}:{no}"
        if header[0] == "begriff":
            add_term(g, row, where, no)
        elif header[0] == "akteur":
            g.actors.add(term_key(row["akteur"]))
        elif header[0] == "verboten":
            add_ban(g, row, where, no)

    known = {term_key(t) for t, _, _ in g.terms} | g.actors
    for ban in g.bans:
        where = f"{GLOSSARY}:{ban.line}"
        for target in split_list(ban.instead) or [""]:
            if term_key(target) not in known:
                g.errors.append(f"FEHLER   {where}: Ersatz '{target}' für '{ban.label}' steht nicht im Glossar")
        for term, ctxs, _ in g.terms:
            if (not ban.contexts or ban.contexts & ctxs) and ban.hits(words(without_parens(term))):
                g.errors.append(f"FEHLER   {where}: Verbot '{ban.label}' trifft den gültigen Begriff '{term}'")
    if not g.has_ban_table:
        g.warnings.append(f"WARNUNG  {GLOSSARY}: Tabelle 'Verbotene Begriffe' fehlt, Synonyme werden nicht erkannt")
    return g


def add_term(g: Glossary, row: dict[str, str], where: str, no: int) -> None:
    term, ctxs = row["begriff"], contexts_of(row.get("kontext", ""))
    if not ctxs:
        g.errors.append(f"FEHLER   {where}: '{term}' hat keinen Kontext")
    for other, other_ctxs, other_no in g.terms:
        if term_key(other) == term_key(term) and ctxs & other_ctxs:
            g.errors.append(f"FEHLER   {where}: '{term}' ist im selben Kontext schon in Zeile {other_no} definiert (UL-1)")
    g.terms.append((term, ctxs, no))
    text = " ".join(row.values())
    if re.search(r"\bSynonyme?\b", text):
        g.warnings.append(f"WARNUNG  {where}: '{term}' duldet Synonyme, sie gehören unter 'Verbotene Begriffe' (UL-2)")
    if "(offen)" in text.lower():
        g.warnings.append(f"WARNUNG  {where}: '{term}' ist offen und darf nicht implementiert werden (UL-5)")


def add_ban(g: Glossary, row: dict[str, str], where: str, no: int) -> None:
    label = row["verboten"].strip("`")
    pattern = [p.lower() for p in PATTERN_RE.findall(ascii_form(label))]
    ctxs = contexts_of(row.get("kontext", ""))
    if not pattern or not ctxs:
        g.errors.append(f"FEHLER   {where}: Verbot braucht einen Begriff und einen Kontext (oder 'alle')")
        return
    g.bans.append(Ban(label, pattern, set() if "alle" in ctxs else ctxs, row.get("stattdessen", ""), no))


def project_contexts(root: Path) -> set[str]:
    base = root / "konzeption" / "domain" / "contexts"
    return {term_key(p.name) for p in base.iterdir() if p.is_dir()} if base.is_dir() else set()


def context_of(rel: Path, contexts: set[str]) -> str | None:
    """Der Kontext ergibt sich aus einem Verzeichnis- oder Dateinamen im Pfad."""
    for part in (*rel.parts[:-1], rel.name.split(".")[0]):
        if term_key(part) in contexts:
            return term_key(part)
    return None


def check_file(root: Path, rel: Path, g: Glossary, contexts: set[str]) -> None:
    if rel == GLOSSARY or rel.parts[0] in UNCHECKED_DIRS or not g.bans:
        return
    ctx = context_of(rel, contexts)
    bans = [b for b in g.bans if b.applies_to(ctx)]
    path_words = words(str(rel))
    for ban in bans:
        if ban.hits(path_words):
            g.errors.append(f"FEHLER   {rel}: verbotener Begriff '{ban.label}' im Pfad, stattdessen '{ban.instead}'")
    path = root / rel
    try:
        if path.stat().st_size > MAX_BYTES:
            g.warnings.append(f"WARNUNG  {rel}: zu groß, Inhalt nicht geprüft")
            return
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return
    for no, line in enumerate(text.splitlines(), 1):
        tokens = words(line)
        for ban in bans:
            if not ban.hits(tokens):
                continue
            if EXCEPTION_RE.search(line):
                g.warnings.append(f"WARNUNG  {rel}:{no}: Ausnahme für '{ban.label}' genutzt")
            else:
                g.errors.append(f"FEHLER   {rel}:{no}: verbotener Begriff '{ban.label}', stattdessen '{ban.instead}'")


def check_model(root: Path, rel: Path, g: Glossary) -> None:
    try:
        m = yaml.safe_load((root / rel).read_text(encoding="utf-8"))
        ctx = term_key(m["context"])
        required = [("Aggregat", a["name"]) for a in m["aggregates"]]
        required += [("Entity", e["name"]) for a in m["aggregates"] for e in a.get("entities", [])]
        advised = [("Value Object", v["name"]) for v in m.get("valueObjects", [])]
        advised += [("Enum", e["name"]) for e in m.get("enums", [])]
        ports = m.get("ports", {}).get("driving", [])
        actors = {a for p in ports for a in split_list(p.get("actor", "")) if a != "system"}
    except (OSError, yaml.YAMLError, KeyError, TypeError, AttributeError):
        g.warnings.append(f"WARNUNG  {rel}: nicht lesbar, zuerst mit dem Skill domain-model validieren")
        return
    for kind, name in required:
        if not g.has(name, ctx):
            g.errors.append(f"FEHLER   {rel}: {kind} '{name}' fehlt im Glossar für den Kontext {m['context']} (UL-4)")
    for kind, name in advised:
        if not g.has(name, ctx):
            g.warnings.append(f"WARNUNG  {rel}: {kind} '{name}' fehlt im Glossar für den Kontext {m['context']}")
    for actor in sorted(actors):
        if term_key(actor) not in g.actors:
            g.errors.append(f"FEHLER   {rel}: Akteur '{actor}' fehlt im Glossar (UL-4)")


def is_model(rel: Path) -> bool:
    return rel.name == "model.yaml" and rel.parts[:3] == ("konzeption", "domain", "contexts")


def is_hidden(rel: Path) -> bool:
    return any(p.startswith(".") for p in rel.parts)


def project_files(root: Path) -> list[Path]:
    res = subprocess.run(
        ["git", "-C", str(root), "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
        capture_output=True, text=True,
    )
    if res.returncode == 0:
        rels = [Path(p) for p in res.stdout.split("\0") if p]
    else:
        rels = [p.relative_to(root) for p in root.rglob("*")]
    return sorted({r for r in rels if not is_hidden(r) and (root / r).is_file()})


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
    if root is None or not (root / GLOSSARY).exists() or not path.is_file():
        return 0
    rel = path.relative_to(root)
    ignored = subprocess.run(["git", "-C", str(root), "check-ignore", "-q", str(rel)], capture_output=True)
    if is_hidden(rel) or ignored.returncode == 0:
        return 0
    g = read_glossary(root)
    if rel != GLOSSARY:
        g.errors.clear()  # Glossarfehler nur melden, wenn das Glossar selbst geschrieben wurde
        check_file(root, rel, g, project_contexts(root))
        if is_model(rel):
            check_model(root, rel, g)
    if g.errors:
        print(
            "Ubiquitous Language verletzt. Den gültigen Begriff verwenden. Neue Begriffe oder geänderte Verbote "
            "nur vorschlagen, die Entscheidung trifft der Mensch (UL-5):\n" + "\n".join(g.errors),
            file=sys.stderr,
        )
        return 2
    return 0


def main(argv: list[str]) -> int:
    if "--hook" in argv:
        return hook_mode()
    root = Path(argv[0] if argv else ".").resolve()
    if not (root / "fabric.yaml").is_file():
        print(f"{root} ist kein Fabrik-Projekt (fabric.yaml fehlt).")
        return 1
    g = read_glossary(root)
    contexts = project_contexts(root)
    for label, ctxs in [(t, c) for t, c, _ in g.terms] + [(b.label, b.contexts) for b in g.bans]:
        for unknown in sorted(ctxs - contexts):
            g.warnings.append(f"WARNUNG  {GLOSSARY}: '{label}' nennt den unbekannten Kontext '{unknown}'")
    files = project_files(root)
    for rel in files:
        check_file(root, rel, g, contexts)
        if is_model(rel):
            check_model(root, rel, g)
    for line in g.errors + g.warnings:
        print(line)
    print(f"\n{len(files)} Datei(en) geprüft: {len(g.errors)} Fehler, {len(g.warnings)} Warnungen")
    return 1 if g.errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

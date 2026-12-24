---
name: architecture-docs
description: "Architekturdokumentation unter konzeption/docs/architektur/: Kontextdiagramm, Bausteinsicht Ebene 0 und je Bounded Context eine Bausteinsicht der Kernklassen mit allen Ports, erzeugt aus dem Domänenmodell. Nutzen, wenn die Dokumentation erzeugt, geprüft oder geändert werden soll oder nach Kontextdiagramm oder Bausteinsicht gefragt wird."
---

# Architekturdokumentation

Jedes Fabrik-Projekt hat eine Architekturdokumentation. Sie wird vollständig aus `fabric.yaml` und den `model.yaml` **erzeugt** und nie von Hand geändert.

## Ablage im Projekt

```
konzeption/docs/architektur/
├── README.md                    # Einstieg mit Verweisen
├── kontextdiagramm.md           # System, Akteure, externe Systeme
├── bausteinsicht-ebene-0.md     # Bounded Contexts und ihre Beziehungen
└── bausteine/<kontext>.md       # Kernklassen und alle Ports eines Kontexts
```

Diagramme sind Mermaid, darunter stehen Tabellen mit den Einzelheiten.

## Woher die Inhalte kommen

| In der Dokumentation | Quelle |
|---|---|
| Name und Beschreibung des Systems | `project` in `fabric.yaml` |
| Akteure | `ports.driving[].actor`, mehrere mit Komma getrennt; `system` erscheint nicht als Akteur |
| Externe Systeme | `ports.driven[]` mit `kind: gateway`: `externalSystems`, ersatzweise der Portname |
| Beziehungen zwischen Kontexten | `integration.consumes` |
| Kernklassen | Aggregate, Entities, Domain Services und die Value Objects, aus denen sie bestehen |
| Ports | `ports.driving` und `ports.driven` mit allen Operationen |
| Erläuterungen | `description` am jeweiligen Modellelement |

Fehlt etwas oder ist es falsch, **das Modell ändern**. Begründungen gehören in ein ADR, nicht in diese Dateien.

## Erzeugen und prüfen

```bash
python3 <dieses-skill-verzeichnis>/scripts/generate_docs.py <projektverzeichnis>          # erzeugen
python3 <dieses-skill-verzeichnis>/scripts/generate_docs.py --check <projektverzeichnis>  # nur prüfen
```

Ein Hook erzeugt die Dokumentation neu, sobald `model.yaml` oder `fabric.yaml` mit den Dateiwerkzeugen geschrieben wird. Er bemerkt keine Änderungen auf anderem Weg (Kommandozeile, Zusammenführen von Ständen, Umbenennen oder Löschen eines Kontexts). Deshalb gehört `--check` zu den Gates.

Bei ungültigen Modellen bleibt der letzte Stand stehen. Dateien ohne den Erzeugungsvermerk in der ersten Zeile werden weder überschrieben noch gelöscht. Dateien entfallener Kontexte werden entfernt.

## Fertig, wenn
- `--check` „aktuell“ meldet,
- jedes Gateway `externalSystems` nennt,
- jeder Kontext und jedes Aggregat eine `description` hat, die Außenstehende verstehen.

---
name: domain-model
description: Format, Schema und Validierung des technikneutralen Domänenmodells (konzeption/domain/contexts/<kontext>/model.yaml) sowie der Vertrag, den jedes Technik-Binding erfüllen muss. Nutzen, wenn ein model.yaml gelesen, geschrieben, geprüft oder in Code übersetzt wird.
---

# Das neutrale Domänenmodell

Das Domänenmodell ist der **Vertrag zwischen Methodik und Technik**. Methodik-Skills erzeugen es, Technik-Bindings übersetzen es in Code. Es enthält **keine** Technikbegriffe (keine Klassen, Annotationen, Tabellen, Endpunkte).

## Ablage im Projekt

```
konzeption/domain/
├── glossary.md                    # Ubiquitous Language (alle Kontexte)
├── context-map.md                 # Beziehungen zwischen Kontexten
└── contexts/<kontext-kleingeschrieben>/
    ├── model.yaml                 # taktisches Modell, MUSS gegen das Schema validieren
    └── notes.md                   # optional: offene Fragen, Entscheidungen
```

## Aufbau von model.yaml

Das maßgebliche Schema liegt in diesem Skill unter `schema/domain-model.schema.json`. Kurzüberblick:

| Element | Bedeutung | Regeln |
|---|---|---|
| `context` | Name des Bounded Context | PascalCase, passt zum Verzeichnis |
| `enums` | Aufzählungen | Werte in KONSTANTEN_SCHREIBWEISE |
| `valueObjects` | unveränderliche Werte ohne Identität | `rules` = Selbstvalidierung |
| `aggregates` | Konsistenzgrenzen mit `identity`, `attributes`, `entities`, `invariants`, `commands`, `events` | Aggregate referenzieren andere Aggregate **nur über deren Identity** |
| `commands` | Zustandsänderungen am Aggregat | `creates`, `params`, `checks` (Invarianten), `emits` (Events), `failsWith` (fachliche Fehler) |
| `domainServices` | Fachlogik über mehrere Aggregate | nur wenn sie zu keinem Aggregat passt |
| `readModels` / `queries` | lesende Sichten | Queries liefern Read Models, nie Aggregate |
| `ports.driving` | Anwendungsfälle nach außen | gruppieren Commands und Queries je Akteur |
| `ports.driven` | was die Anwendung braucht | `repository` (je Aggregat), `gateway` (mit `externalSystems`: Namen der Fremdsysteme), `publisher` |
| `integration` | Published Language zwischen Kontexten | `publishes` (eigene Events), `consumes` (fremdes Event → eigenes Command) |

**Typen:** `string`, `text`, `integer`, `decimal`, `boolean`, `date`, `time`, `datetime` (Zeitpunkt, UTC), `duration`, `uuid`, ein im Kontext definierter Name (Enum, Value Object, Identity, Read Model) oder `list<...>` davon.

**Namen:** ASCII ohne Umlaute (`Gebuehr`, nicht `Gebühr`). Im Glossar steht die natürliche Schreibweise.

## Validieren

Nach jeder Änderung an einem model.yaml:

```bash
python3 <dieses-skill-verzeichnis>/scripts/validate_model.py konzeption/domain/contexts
```

Das Skript prüft das Schema **und** die Querbezüge: unbekannte Typen, Events, die ein Command emittiert, aber nicht definiert sind, ungeprüfte Invarianten, Operationen ohne Driving Port, Gateways ohne `externalSystems`, Aggregate ohne Repository, konsumierte Events, die der Upstream-Kontext nicht veröffentlicht. Fehler sind zu beheben, Warnungen bewusst zu entscheiden und in `notes.md` zu begründen.

Das Plugin registriert diesen Check zusätzlich als Hook: Wer `model.yaml` schreibt, bekommt Fehler sofort zurückgemeldet.

## Übersetzung in Code

Die Übersetzung übernimmt das Technik-Binding. Was jedes Binding leisten muss, steht in `tech-binding-contract.md` (in diesem Skill-Verzeichnis). Bei jeder Implementierungsarbeit lesen.

---
name: ports-adapters
description: "Ports & Adapters (hexagonale Architektur): Schichten, Abhängigkeitsregel, Driving und Driven Ports, Adapter und deren automatische Prüfung. Nutzen beim Festlegen der Ports im Modell, beim Implementieren oder Reviewen von Code-Struktur und Abhängigkeiten."
---

# Ports & Adapters

## Schichten (technikneutral)

```
          Driving Adapter (API, UI, Event-Konsument, Scheduler)
                    │ ruft
                    ▼
   ┌──────── Driving Port (Anwendungsfall-Schnittstelle) ────────┐
   │  application:  Anwendungsfall-Implementierung (orchestriert) │
   │         │ nutzt                     │ nutzt                  │
   │         ▼                           ▼                        │
   │  domain: Aggregate, VOs,     Driven Port (Schnittstelle)     │
   │  Events, Domain Services            ▲                        │
   └─────────────────────────────────────┼────────────────────────┘
                                         │ implementiert
                Driven Adapter (Persistenz, externe Systeme, Messaging)
```

| Schicht | Enthält | Darf abhängen von |
|---|---|---|
| `domain` | Aggregate, Entities, Value Objects, Identities, Enums, Events, fachliche Fehler, Domain Services | **nichts** außer der Standardbibliothek der Sprache |
| `application` | Driving Ports, Driven Ports, Anwendungsfälle, Command-/Query-Objekte, Read Models | `domain` |
| `adapter` | Driving und Driven Adapter, Mapping, Framework-Konfiguration | `application`, `domain` |

## Abhängigkeitsregel
1. Abhängigkeiten zeigen **nur nach innen**: adapter → application → domain.
2. `domain` kennt kein Framework, keine Persistenz, keine Serialisierung, keine Annotationen eines Frameworks.
3. Adapter kennen sich nicht gegenseitig.
4. Bounded Contexts kennen sich nur über deren **Published Language** (veröffentlichte Events und deren Datentypen), nie über interne Klassen.
5. Jedes Technik-Binding **prüft diese Regeln automatisch** (Architekturtest oder Lint). Ein Verstoß bricht den Build.

## Ports im Modell festlegen

**Driving Ports** (`ports.driving`): ein Port pro Akteur oder Anwendungsfallgruppe, z. B. `Ausleihen` für Leserinnen und Leser, `BestandVerwalten` für das Bibliothekspersonal. Operationen sind Commands und Queries des Modells. Für Integration gibt es einen eigenen Driving Port mit `actor: system`, der von einem Event-Konsumenten-Adapter aufgerufen wird.

**Driven Ports** (`ports.driven`):
- `repository`: eines pro Aggregat, Name `<Aggregat>Repository`
- `gateway`: externes System in der Sprache *unseres* Modells (`MahngebuehrenGateway`, nicht `StripeClient`). Wie das Fremdsystem wirklich heißt, steht unter `externalSystems` und erscheint im Kontextdiagramm
- `publisher`: Veröffentlichung von Domain Events

## Anwendungsfall-Ablauf (Standard für Commands)
1. Driving Adapter übersetzt die Anfrage in ein Command-Objekt.
2. Der Anwendungsfall lädt das Aggregat über das Repository (oder erzeugt es per Factory-Command).
3. Das Aggregat führt den Command aus, prüft Invarianten und sammelt Events.
4. Der Anwendungsfall speichert das Aggregat und übergibt die Events dem Publisher. Speichern und Veröffentlichen sind konsistent (Transaktion oder Outbox, je nach Binding).
5. Der Driving Adapter übersetzt Ergebnis oder fachlichen Fehler in seine Antwortform.

Queries umgehen das Aggregat und lesen direkt ein Read Model über einen dafür vorgesehenen Driven Port oder das Repository.

## Review-Checkliste
- [ ] Keine Framework-Abhängigkeit in `domain`
- [ ] Jede Driving-Port-Operation existiert im Modell, und umgekehrt
- [ ] Driven Ports in Fachsprache benannt, keine Herstellernamen
- [ ] Adapter enthalten keine Fachregeln (nur Übersetzen)
- [ ] Kein Zugriff auf Interna eines anderen Kontexts
- [ ] Architekturprüfung des Bindings läuft und ist grün

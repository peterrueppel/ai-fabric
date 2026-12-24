---
name: user-stories
description: "User Stories mit Akzeptanztests in Gherkin unter konzeption/stories/<kontext>/<operation>/: Ablage, Format und Regeln. Nutzen, wenn nach der Analyse Stories erstellt, geändert, umgesetzt oder geprüft werden."
---

# User Stories und Akzeptanztests

Eine Story beschreibt **eine Operation** eines Driving Ports (Command oder Query) aus Sicht des Akteurs. Sie entsteht, sobald die Analyse der Operation abgeschlossen ist. Story und Akzeptanztests sind technikfrei und folgen dem Modell: Sie erfinden keine Fachregeln.

## Ablage im Projekt

```
konzeption/stories/<kontext>/<operation>/
├── story.md
└── acceptance-tests/
    └── <operation>.feature
```

`<kontext>` und `<operation>` werden kleingeschrieben mit Bindestrich geschrieben (`verleih/medium-ausleihen`). Jede Story hat ihr eigenes Verzeichnis.

## story.md

```markdown
# Medium ausleihen

**Als** Mitglied
**möchte ich** ein Medium ausleihen,
**damit** ich es zu Hause nutzen kann.

## Beschreibung
Ausgangslage, Ablauf und Ergebnis in wenigen Sätzen aus Sicht des Akteurs.

## Regeln
- INV-1: Ein Mitglied hat höchstens fünf offene Ausleihen.

## Bezug
- Kontext: Verleih
- Operation: `MediumAusleihen`
- Akzeptanztests: `acceptance-tests/medium-ausleihen.feature`
- Annahmen und offene Fragen: siehe `notes.md` des Kontexts
```

- Der Akteur ist der Akteur des Driving Ports. Bei `actor: system` steht dort das auslösende System oder Event.
- Das „damit“ nennt den fachlichen Nutzen. Ist er nicht bekannt, als **(Annahme)** kennzeichnen und als offene Frage festhalten.

## Akzeptanztests (Gherkin)

```gherkin
# language: de
Funktionalität: Medium ausleihen

  Szenario: Verfügbares Medium wird ausgeliehen
    Angenommen das Medium "Atlas" ist verfügbar
    Wenn das Mitglied "M-1" das Medium "Atlas" ausleiht
    Dann ist das Medium "Atlas" an das Mitglied "M-1" ausgeliehen

  Szenario: INV-1 Die sechste Ausleihe wird abgelehnt
    Angenommen das Mitglied "M-1" hat 5 offene Ausleihen
    Wenn das Mitglied "M-1" das Medium "Atlas" ausleiht
    Dann wird die Ausleihe mit "AusleihlimitErreicht" abgelehnt
```

Regeln:
- Je Story mindestens ein Erfolgsfall, je `failsWith`-Fehler ein Szenario und je geprüfter Invariante ein Szenario. Der Szenarioname nennt die ID der Invariante, der erwartete Fehler steht mit seinem Namen im Schritt `Dann`.
- Bei Queries: je ein Szenario mit und ohne Treffer, dazu fachlich relevante Filter und Sortierungen.
- Schritte beschreiben fachliches Verhalten, keine Oberfläche und keine Technik (kein „klickt“, „sendet eine Anfrage“, „Statuscode“).
- Nur Begriffe aus dem Glossar (Skill `ubiquitous-language`), Beispielwerte konkret.
- Gemeinsame Ausgangslage unter `Grundlage`, Varianten derselben Regel als `Szenariogrundriss` mit `Beispiele`.

Die Feature-Dateien sind die **einzige Quelle** der Szenarien. In `notes.md` werden sie nicht wiederholt.

## Pflege
- Ändern sich Akteur, Parameter, Regeln, `failsWith` oder Ergebnis einer Operation, werden Story und Szenarien im selben Zug nachgezogen.
- Entfällt oder heißt eine Operation anders, wird ihr Verzeichnis entfernt oder umbenannt.
- Stehen in `notes.md` noch Szenarien aus früheren Läufen, werden sie in die Feature-Dateien übernommen und dort entfernt.

## Fertig-Kriterien
Jede Operation der Driving Ports des Kontexts hat ein Verzeichnis mit `story.md` und Feature-Datei, die Regeln zu den Szenarien sind erfüllt und die Sprachprüfung meldet keine Fehler.

---
name: decision-log
description: "Projektprotokoll unter protokolle/: hält jeden Arbeitsschritt und jede Entscheidung von Mensch und Claude nachvollziehbar fest. Nutzen in jedem Fabrik-Projekt und jedem Repo mit protokolle/, sobald etwas geändert, entschieden, freigegeben oder verworfen wurde, und wenn gefragt wird, wann, warum oder von wem etwas entschieden wurde."
---

# Projektprotokoll

Das Protokoll beantwortet später: **Was wurde wann getan, wer hat was entschieden, und warum?**

Ablage: `protokolle/<JJJJ-MM-TT>.md`, eine Datei je Tag, neueste Einträge **unten**. Fehlt Datei oder Verzeichnis, anlegen. Die Dateien werden mit versioniert.

## Wer schreibt, wann
- Nur die **Hauptsession** schreibt. Agents halten eigene Entscheidungen und Annahmen in ihrem Bericht unter `berichte/` fest (Skill `delivery-process`), die Hauptsession übernimmt sie von dort und vergibt die Nummern.
- Ein Eintrag je Arbeitsrunde, vor dem Abschluss der Antwort. Auch eine Entscheidung ohne Dateiänderung bekommt einen Eintrag. Reine Auskunftsfragen nicht.
- Vor einem Commit schreiben, damit der Eintrag im selben Commit landet. Den Hash nicht nachtragen, er steht in der Versionsgeschichte.

## Format

```markdown
# Protokoll 2026-03-14

## 10:42 /design-ux Verleih MediumAusleihen
**Anlass:** Bedienung der Ausleihe abstimmen

**Schritte**
1. Drei Varianten entworfen
2. Variante B nachgeschärft und Spezifikation geschrieben

**Entscheidungen**
| Nr. | Wer | Entscheidung | Alternativen | Grund |
|---|---|---|---|---|
| E1 | Mensch | Ausleihe als Aktion in der Trefferliste | eigene Seite, geführte Schritte | weniger Wege an der Theke |
| E2 | Claude | Leihfrist wird nur angezeigt | eingeben lassen | Frist ergibt sich aus dem Modell |
| E3 | Claude (Annahme) | Höchstens 50 Treffer je Seite | alle anzeigen | im Modell nicht festgelegt |

**Ergebnis:** `konzeption/ux/verleih/medium-ausleihen.md` freigegeben, Sprachprüfung ohne Fehler
**Offen:** E3 bestätigen
```

Leere Abschnitte weglassen. `Nr.` zählt je Tag fortlaufend. Verweis aus anderen Dateien: `2026-03-14/E1`.

## Regeln
- **Wer:** `Mensch` nur bei einer ausdrücklichen Aussage, Auswahl oder Freigabe. Folgt der Mensch einem Vorschlag, steht im Grund „Vorschlag Claude“. Was Claude ohne Rückfrage festlegt, ist `Claude`, was ungeklärt vorausgesetzt wird, `Claude (Annahme)`.
- **Grund:** Nennt der Mensch keinen, „nicht genannt“ schreiben, nie einen erfinden.
- **Was zählt als Entscheidung:** eine Festlegung, die auch anders hätte ausfallen können und Folgen hat. Selbstverständliches und einzelne Werkzeugaufrufe gehören nicht hinein.
- **Ehrlich:** auch Fehlschläge, übersprungene Prüfungen und verworfene Wege festhalten.
- **Nur anhängen:** Alte Einträge nicht umschreiben. Eine geänderte Entscheidung ist ein neuer Eintrag mit „ersetzt 2026-03-14/E1“.
- **Nicht doppeln:** Steht die ausführliche Begründung in einem ADR, in `ux.md` oder `notes.md`, kurz zusammenfassen und dorthin verweisen.
- **Vertrauliches:** keine Zugangsdaten und keine personenbezogenen Daten. `Mensch` statt Namen, Eingaben sinngemäß statt wörtlich.

## Absicherung
Die Protokollpflicht gilt in jedem Projekt mit `fabric.yaml`. Andere Repos schalten sie ein, indem sie `protokolle/` mit einer ersten Datei anlegen.

Ein Hook erinnert bei jeder Eingabe an das Protokoll. Er hält den Abschluss einmal an, wenn sich nicht ignorierte Projektdateien geändert haben, aber kein Eintrag geschrieben wurde (braucht Versionsverwaltung). Entscheidungen ohne Dateiänderung kann er nicht erkennen, dafür gilt die Regel oben.

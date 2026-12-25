---
name: ux-design
description: "UX-Design vor der Implementierung: Seitenstruktur je Kontext und Bedienung je Operation im Dialog mit dem Menschen abstimmen, als klickbare Entwürfe zeigen und als freigegebene Spezifikation unter konzeption/ux/ festhalten. Nutzen, wenn eine Oberfläche entworfen, eine UX-Spezifikation geschrieben, geändert, umgesetzt oder geprüft wird."
---

# UX-Design

Die UX-Spezifikation legt fest, **wie Menschen eine Operation bedienen**. Was fachlich möglich ist, steht im Modell. Wie die Oberfläche gebaut wird, entscheidet das Technik-Binding.

## Regeln

- **UX-1 Der Mensch entscheidet.** Entwürfe sind Vorschläge. Nur der Mensch gibt eine Spezifikation frei, und zwar ausdrücklich. Schweigen oder ein Themenwechsel ist keine Freigabe.
- **UX-2 Keine Fachlogik erfinden.** Jede angezeigte Angabe stammt aus einem Read Model, jede Eingabe aus einem Parameter, jede Aktion aus einer Operation eines Driving Ports. Fehlt etwas, ist das eine **Modelllücke**: zuerst das Modell ändern, dann weiter entwerfen.
- **UX-3 Vom Ziel her entwerfen.** Ausgangspunkt ist, was der Akteur erreichen will, nicht die Liste der Parameter.
- **UX-4 Alle Zustände entwerfen.** Der Erfolgsfall allein ist kein fertiger Entwurf.
- **UX-5 Fachsprache.** Sichtbare Texte folgen dem Glossar (Skill `ubiquitous-language`), in natürlicher Schreibweise mit Umlauten.
- **UX-6 Technikfrei.** Die Spezifikation nennt keine Frameworks und keine Komponenten einer Bibliothek.

## Ablage im Projekt

```
konzeption/ux/<kontext-kleingeschrieben>/
├── ux.md                          # Seiten, Navigation, Muster und Entscheidungen des Kontexts
├── <operation>.md                 # Spezifikation je Operation (kebab-case, z. B. medium-ausleihen.md)
├── <operation>.html               # freigegebener klickbarer Entwurf
└── <operation>.variante-<x>.html  # nur während der Abstimmung
```

`ux.md` und jede Spezifikation beginnen mit ihrem Status:

```markdown
---
status: entwurf        # oder: freigegeben
freigegeben: <Datum>   # erst bei der Freigabe eintragen
---
```

**Freigabe verfällt:** Ändern sich Akteur, Parameter, `failsWith` oder das Ergebnis (`returns`, Read Model) einer Operation, geht ihre Spezifikation zurück auf `entwurf`. Dasselbe gilt für `ux.md` und jede Spezifikation, die inhaltlich geändert wird. Reine Tippfehlerkorrekturen sind ausgenommen.

## ux.md (je Kontext)

```markdown
# UX <Kontext>

## Akteure und Ziele
| Akteur | Ziel | Nutzungssituation (Gerät, Häufigkeit, Zeitdruck, Verbindung) |

## Seiten
| Seite | Zweck | Operationen | Erreichbar über |

## Navigation
Einstieg und Wege zwischen den Seiten.

## Gemeinsame Muster
Rückmeldungen, Bestätigungen, Listen, Formulare, Umgang mit Fehlern.

## Entscheidungen
| Datum | Entscheidung | Verworfene Alternativen | Grund |
```

- Eine Seite darf mehrere Operationen vereinen, und eine Operation darf ohne eigene Seite auskommen (z. B. als Aktion in einer Liste). Maßgeblich ist der Ablauf des Akteurs.
- Jede Seite gehört zu genau einem Kontext. Andere Kontexte werden über Navigation erreicht.
- **Ohne Verbindung:** Soll ein Akteur Operationen ohne Verbindung zum Backend nutzen können, nennt `ux.md` unter „Gemeinsame Muster“ diese Operationen, wie alt Angaben sein dürfen und was der Akteur über noch nicht übertragene Eingaben erfährt. Jede betroffene Spezifikation bekommt den Zustand „ohne Verbindung“ und beschreibt für jeden `failsWith`-Fehler, wie er erscheint, wenn er erst bei der späteren Übertragung auftritt.
- Hat ein anderer Kontext schon eine freigegebene `ux.md`, deren Muster übernehmen oder die Abweichung als Entscheidung begründen.

## Spezifikation je Operation

```markdown
# <Operation>

- **Akteur und Ziel:** ...
- **Seite:** Name aus ux.md
- **Auslöser:** wie der Akteur hierher kommt

## Ablauf
Nummerierte Schritte aus Sicht des Akteurs, bis das Ziel erreicht ist.

## Angaben und Eingaben
| Element | Quelle im Modell | Beschriftung | Darstellung, Vorbelegung, Hilfe |

## Zustände
| Zustand | Was der Akteur sieht | Was er tun kann |

## Fehler
| Fehler | Text | Ort der Anzeige | Ausweg für den Akteur |

## Barrierefreiheit
Besonderheiten dieses Ablaufs, z. B. Fokus nach dem Absenden.
```

**Zustände:** Ausgangslage, lädt, leer, Erfolg, technischer Fehler. Trifft einer nicht zu, das mit Grund vermerken.

**Fehler:** eine Zeile für **jeden** `failsWith`-Fehler, dazu ungültige Eingabe und „nicht gefunden“, falls möglich. Ein guter Text sagt, was los ist und was jetzt hilft: „Das Medium ist bereits ausgeliehen. Du kannst es vormerken.“ Der angebotene Ausweg muss als Operation existieren.

## Barrierefreiheit (Mindestmaß)
- Vollständig mit der Tastatur bedienbar, Fokus sichtbar, Reihenfolge folgt dem Ablauf
- Jedes Eingabefeld hat eine dauerhaft sichtbare Beschriftung
- Bedeutung nie nur über Farbe, Textkontrast mindestens 4,5:1
- Fehler stehen am betroffenen Element, Statusänderungen werden auch für Screenreader angekündigt

## Entwürfe
- Eine einzelne HTML-Datei ohne externe Abhängigkeiten, die sich direkt im Browser öffnen lässt. HTML ist hier nur das Zeichenmedium, **kein** Quellcode für die Umsetzung.
- Bewusst schlicht: Aufbau, Ablauf und Texte zählen, nicht Farben und Schmuck.
- Realistische Beispieldaten in der Fachsprache, keine Blindtexte und keine echten Personendaten.
- Ein klar abgesetzter Umschalter zeigt alle Zustände und Fehler. Er gehört nicht zum Entwurf und ist so beschriftet.
- Varianten unterscheiden sich im **Bedienkonzept** (z. B. eigene Seite, Aktion in der Liste, geführte Schritte), nicht nur in der Anordnung.
- Weichen Entwurf und Spezifikation voneinander ab, gilt die Spezifikation. Vor der Freigabe beide angleichen.

## Fertig-Kriterien
- [ ] `ux.md` ist freigegeben und ordnet die Operation einer Seite zu
- [ ] Jeder Parameter ist eine Eingabe, vorbelegt oder ergibt sich nachvollziehbar aus dem Ablauf
- [ ] Jede Angabe hat eine Quelle im Modell, keine offene Modelllücke
- [ ] Alle Zustände und jeder `failsWith`-Fehler sind beschrieben und im Entwurf zu sehen
- [ ] Mindestmaß der Barrierefreiheit eingehalten
- [ ] Sprachprüfung ohne Fehler, keine offenen Begriffe
- [ ] Nur noch der gewählte Entwurf vorhanden, Entscheidung in `ux.md` begründet
- [ ] Der Mensch hat die Spezifikation ausdrücklich freigegeben

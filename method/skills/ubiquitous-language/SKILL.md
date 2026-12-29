---
name: ubiquitous-language
description: "Policy für die Ubiquitous Language: Das Glossar ist verbindlich, Synonyme sind verboten, neue oder geänderte Begriffe brauchen eine fachliche Entscheidung. Enthält Regeln, Glossarformat und Prüfskript. Nutzen, sobald Fachbegriffe in Glossar, Modell, Szenarien, API-Vertrag, Code, Tests oder Oberflächentexten geschrieben, umbenannt oder geprüft werden."
---

# Policy: Ubiquitous Language

`konzeption/domain/glossary.md` ist die **einzige Quelle** der Fachsprache. Sie gilt in Gesprächen, Modell, Szenarien, API-Vertrag, UX-Spezifikation, Code, Tests, Fehlermeldungen und Oberflächentexten. Die Policy gilt in jedem Fabrik-Projekt und ist nicht abwählbar.

## Regeln

- **UL-1 Ein Begriff, eine Bedeutung.** Innerhalb eines Kontexts hat jeder Begriff genau eine Bedeutung und jede Bedeutung genau einen Begriff.
- **UL-2 Keine Synonyme.** Bekannte Synonyme werden nicht geduldet, sondern stehen unter „Verbotene Begriffe“ mit dem Begriff, der stattdessen gilt.
- **UL-3 Wörtlich übernehmen.** Kein Übersetzen, Abkürzen, Verallgemeinern oder Umschreiben: `Ausleihe` wird nicht zu `Loan`, `Ausl`, `Vorgang` oder `Leihdaten`. Erlaubt sind nur die ASCII-Schreibweise, Beugung in Fließtext und technische Zusätze, die das Struktur-Mapping des Bindings vorsieht.
- **UL-4 Erst das Glossar, dann der Rest.** Fehlt ein Begriff, wird er zuerst im Glossar geklärt, dann im Modell und erst danach im Code verwendet.
- **UL-5 Der Mensch entscheidet über Sprache.** Agents dürfen Begriffe vorschlagen, aber weder still einführen noch umdeuten, umbenennen oder ein Verbot aufheben. Vorschläge tragen im Glossar die Markierung **(offen)**, bis sie bestätigt sind. Offene Begriffe werden nicht implementiert.
- **UL-6 Kontextgrenzen achten.** Es gilt die Bedeutung des eigenen Kontexts. Fremde Begriffe werden an der Grenze übersetzt (`integration.consumes[].translation`).
- **UL-7 Umbenennen ist vollständig.** Glossar, Modell, Szenarien, API-Vertrag, UX-Spezifikation, Code, Tests und Texte ändern sich zusammen. Der alte Begriff wird verboten. Bei Published Language die Kompatibilität beachten.

## Glossarformat

```markdown
## Begriffe
| Begriff | Kontext | Bedeutung | Nicht zu verwechseln mit |
|---|---|---|---|
| Ausleihe | Verleih | Überlassung eines Mediums an ein Mitglied bis zur Leihfrist | Vormerkung |

## Akteure
| Akteur | Aufgabe |
|---|---|
| Mitglied | Leiht Medien aus |

## Verbotene Begriffe
| Verboten | Kontext | Stattdessen | Grund |
|---|---|---|---|
| Leihvorgang | alle | Ausleihe | Synonym |
| Kunde* | Verleih | Mitglied | Mitglieder kaufen nichts |
```

- **Kontext:** ein Kontext, mehrere mit Komma getrennt oder `alle`.
- **Verboten:** trifft ganze Wörter, auch als Teil von Bezeichnern (`LeihvorgangStarten`, `leihvorgang-starten`). Groß- und Kleinschreibung und Umlaute spielen keine Rolle. `*` steht für beliebige Zeichen: `Kunde*` trifft auch `Kunden` und `Kundennummer`. Ohne `*` wird die Mehrzahl **nicht** getroffen.
- **Stattdessen:** muss selbst als Begriff oder Akteur im Glossar stehen.

## Prüfen

```bash
python3 <dieses-skill-verzeichnis>/scripts/check_language.py <projektverzeichnis>
```

| Befund | Stufe |
|---|---|
| Verbotener Begriff in Datei oder Dateiname | Fehler |
| Aggregat, Entity oder Akteur des Modells fehlt im Glossar | Fehler |
| Begriff im selben Kontext doppelt, Verbot widerspricht dem Glossar oder nennt keinen gültigen Ersatz | Fehler |
| Value Object oder Enum fehlt im Glossar, Synonym im Glossar geduldet, Begriff offen, Ausnahme genutzt | Warnung |

Fehler werden behoben. Warnungen werden bewusst entschieden und in `notes.md` begründet. Geprüft werden alle Textdateien, die die Versionsverwaltung nicht ignoriert, außer versteckten Verzeichnissen, dem Glossar selbst sowie `protokolle/` und `berichte/` (dort werden verworfene Begriffe zitiert). Ein Hook prüft zusätzlich jede geschriebene Datei sofort.

**Ausnahme:** Nur für Wörter, die ein Fremdsystem vorgibt, in derselben Zeile: `ubiquitous-language: erlaubt (<Grund>)`. Ein Grund ist Pflicht. Ausnahmen brauchen die Zustimmung des Menschen.

## Was das Skript nicht erkennt

Es findet nur **bekannte** Verbote. Neu erfundene Synonyme, Übersetzungen und verschobene Bedeutungen findet das Review:

1. Lässt sich jeder fachliche Bezeichner und jeder sichtbare Text auf Glossar oder Modell zurückführen?
2. Wird der Begriff in der Bedeutung **dieses** Kontexts verwendet?
3. Gibt es Füllwörter, hinter denen sich ein Fachbegriff versteckt (`Daten`, `Info`, `Vorgang`, `Objekt`, `verarbeiten`, `Status` ohne Bezug)?
4. Sagen Testnamen und Fehlermeldungen dasselbe wie Invariante und Fehlername?

Jeder so gefundene Begriff ist ein **Muss**-Befund. Dazu gehört der Vorschlag, ihn unter „Verbotene Begriffe“ aufzunehmen, damit er künftig automatisch auffällt.

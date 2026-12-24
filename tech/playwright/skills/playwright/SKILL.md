---
name: playwright
description: Technik-Binding "playwright" (Rolle systemtest). Führt die Gherkin-Akzeptanztests der Stories als Ende-zu-Ende-Tests im Browser gegen das laufende Gesamtsystem aus, mit Playwright und playwright-bdd. Nutzen, wenn fabric.yaml stack.systemtest.binding = playwright ist und Systemtests angelegt, geändert, ausgeführt oder geprüft werden.
---

# Binding playwright (Rolle: systemtest)

Erfüllt den Vertrag `tech-binding-contract.md` aus dem Skill `fabric-method:domain-model`. Platzhalter: `{ctx}` = Kontext kleingeschrieben, `{op}` = Operation in kebab-case. Die Systemtests kennen das System nur von außen: über die Oberfläche, den API-Vertrag und den Systemtest-Modus des Backends. Sie importieren keinen Anwendungscode.

## 1. Typ-Mapping

Werte aus den Szenarien werden so eingegeben und geprüft, wie die UX-Spezifikation sie darstellt (Beschriftung, Format, Einheit). Parameter in Schritten: `{string}`, `{int}`, `{float}`, für Aufzählungen `{string}` mit dem Wert aus dem Modell.

## 2. Struktur-Mapping

```
{path}/
├── package.json
├── playwright.config.ts           # Story-Auswahl, Start des Systems
├── schritte/
│   ├── test.ts                    # createBdd, Zurücksetzen vor jedem Szenario
│   └── {ctx}/{thema}.ts           # Schrittdefinitionen
└── seiten/{ctx}/{seite}.ts        # Seitenobjekte je Seite aus konzeption/ux/{ctx}/ux.md
```

| Quelle | Konstrukt |
|---|---|
| Story der Operation | Eintrag `'{ctx}/{op}'` in `stories` in `playwright.config.ts`. Die Feature-Dateien bleiben unter `konzeption/stories/` und werden nicht geändert |
| Schritt | `Given` / `When` / `Then` aus `schritte/test.ts`; die deutschen Schlüsselwörter passen dazu |
| Seite der UX-Spezifikation | Seitenobjekt. Elemente nur über Rolle, Beschriftung und sichtbaren Text (`getByRole`, `getByLabel`, `getByText`), keine CSS-Selektoren, keine Test-IDs. Lässt sich ein Element so nicht finden, ist das eine Lücke der Oberfläche: melden |
| `failsWith`-Fehler | `Dann ... "X" abgelehnt` prüft den Text, den die UX-Spezifikation für `X` vorgibt |
| `Angenommen` | Ausgangslage über den API-Vertrag herstellen, nicht über die Oberfläche |
| Operation mit `actor: system` | `Wenn` ruft den API-Vertrag. Hat die Operation keinen Weg von außen, als Lücke melden und die Story nicht eintragen |

Schritte enthalten keine Fachlogik und prüfen das sichtbare Ergebnis. Gleichlautende Schritte nur einmal definieren.

## 3. Abhängigkeitsregel und ihre Durchsetzung

`schritte/` und `seiten/` importieren nichts außerhalb von `{path}`. Geprüft mit `npx tsc --noEmit` über eine `tsconfig.json` mit `rootDir: "."`: Ein Import von außen ist ein Fehler.

## 4. Schnitt nach Kontexten

Ein Unterordner je Bounded Context in `schritte/` und `seiten/`. Szenarien, die mehrere Kontexte brauchen, stellen die Ausgangslage über deren API-Verträge her.

## 5. API-Vertrag

Aufrufe für Ausgangslage und `actor: system` halten sich exakt an `umsetzung/contracts/openapi/{ctx}.yaml`.

## 6. Tests

- Jedes Szenario der eingetragenen Stories ist ein Systemtest. Fehlende Schritte lassen schon die Erzeugung scheitern.
- Jedes Szenario beginnt mit leerem Bestand (Zurücksetzen im Systemtest-Modus). Deshalb `workers: 1`.
- Keine festen Wartezeiten, nur die wartenden Prüfungen (`await expect(...)`).
- Weist schon die Oberfläche eine Eingabe ab, erreicht das Szenario die Regel im Backend nicht. Die Tests des Backends bleiben dafür zuständig.
- Braucht ein Szenario ein bestimmtes Datum, stellt die Ausgangslage die Uhr über den Systemtest-Modus.

## 7. Projektgerüst und Befehle

Gerüst unter `stack.systemtest.path`:
- `npm init -y`, dann `npm i -D @playwright/test playwright-bdd typescript @types/node` und `npx playwright install chromium`
- Vorlagen `templates/playwright.config.ts` und `templates/test.ts` (nach `schritte/`) kopieren und Platzhalter ersetzen. Die Startbefehle kommen aus dem Befehl **start für Systemtests** der Bindings von Backend und Frontend
- `tsconfig.json` (siehe 3.), `.gitignore` mit `node_modules/`, `.features-gen/`, `test-results/`, `playwright-report/`

| Befehl | Aufruf (im `path`) |
|---|---|
| build | `npx bddgen && npx tsc --noEmit` |
| test | `npx bddgen && npx playwright test` |
| architekturprüfung | `npx tsc --noEmit` |
| start | entfällt, `test` startet das System selbst |

Die Tests laufen auf eigenen Ports und verwenden nie ein schon laufendes System (`reuseExistingServer: false`), denn sie löschen den Bestand. Sind die Ports belegt, abbrechen und melden, keine fremden Prozesse beenden.

## 8. Optionen (`stack.systemtest.options`)

| Schlüssel | Standard | Bedeutung |
|---|---|---|
| `backendPort` | `18080` | Port des Backends während der Systemtests |
| `frontendPort` | `14200` | Port der Oberfläche während der Systemtests |
| `browser` | `chromium` | auch `firefox`, `webkit` |

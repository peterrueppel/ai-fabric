---
name: delivery-process
description: Liefer-Prozess der KI-Fabrik mit Phasen, Quality Gates, Projekt-Layout und fabric.yaml (Auswahl von Methodik und Technik-Bindings). Nutzen zu Beginn jeder Fabrik-Arbeit in einem Projekt, um zu wissen, welche Phase ansteht und welche Skills und Bindings zu laden sind.
---

# Liefer-Prozess der KI-Fabrik

Der Prozess kennt weder eine Fachdomäne noch eine Technik. Er steuert, **wann** welche Methodik-Skills und welche Technik-Bindings arbeiten und **woran** ein Schritt als fertig gilt.

## fabric.yaml (im Projekt-Root)

```yaml
fabricVersion: 1
project:
  name: <name>
  description: <ein Satz>
method:                         # Skills aus dem Plugin fabric-method
  - ddd-strategic
  - ddd-tactical
  - ports-adapters
  - rest-api-contract
architecture:
  style: modular-monolith       # oder: services (ein Deployable je Kontext)
stack:
  backend:
    binding: <binding>          # → Plugin tech-<binding>, Skill tech-<binding>:<binding>
    path: umsetzung/backend
    options: { ... }            # siehe Abschnitt „Optionen“ der SKILL.md des Bindings
  frontend:
    binding: <binding>
    path: umsetzung/frontend
    options: { ... }
  systemtest:                   # optional: Akzeptanztests gegen das Gesamtsystem
    binding: <binding>
    path: umsetzung/e2e
    options: { ... }
```

**Binding auflösen:** Für `stack.<rolle>.binding: X` den Skill `X` aus dem Plugin `tech-X` laden. Ist das Plugin nicht installiert, abbrechen und darauf hinweisen. Nichts aus dem Gedächtnis improvisieren.

## Projekt-Layout

```
fabric.yaml
CLAUDE.md
konzeption/
├── stories/<kontext>/<operation>/  # User Story und Akzeptanztests (Skill user-stories)
├── ux/<kontext>/                   # abgestimmte Bedienung: Seiten, Spezifikationen, Entwürfe (Skill ux-design)
└── docs/
    ├── architektur/                # Kontextdiagramm und Bausteinsichten, aus dem Modell erzeugt (Skill architecture-docs)
    └── decisions/                  # Architekturentscheidungen (ADR), nummeriert
umsetzung/
├── domain/                         # Fachlichkeit, technikfrei (Skill domain-model)
├── contracts/openapi/              # API-Verträge, aus dem Modell abgeleitet (Skill rest-api-contract)
├── backend/                        # Code des Backend-Bindings (stack.backend.path)
├── frontend/                       # Code des Frontend-Bindings (stack.frontend.path)
└── e2e/                            # optional: Systemtests (stack.systemtest.path)
protokolle/                         # Schritte und Entscheidungen je Tag (Skill decision-log)
```

Dieses Layout gilt für **jedes** Fabrik-Projekt und ist nicht konfigurierbar. Jeder `path` in `fabric.yaml` liegt unter `umsetzung/`. Prüfen:

```bash
python3 <dieses-skill-verzeichnis>/scripts/check_layout.py <projektverzeichnis>
```

Ein Hook führt die Prüfung bei jedem Sitzungsstart aus. Weicht ein Projekt ab, das melden und die Umstellung vorschlagen, bevor eine Phase beginnt. Nichts am alten Ort anlegen oder weiterpflegen.

## Phasen und Gates

| Phase | Command | Ergebnis | Gate (alles muss erfüllt sein) |
|---|---|---|---|
| 1. Discover | `/discover` | Glossar, Context Map, Modellgerüst je Kontext, erste Architekturdokumentation | Fertig-Kriterien aus `ddd-strategic`; Validator und Sprachprüfung ohne Fehler; Architekturdokumentation aktuell |
| 2. Design | `/design-context <Kontext>` | vollständiges `model.yaml`, je Operation User Story mit Akzeptanztests unter `konzeption/stories/`, `umsetzung/contracts/openapi/<kontext>.yaml` | Validator und Sprachprüfung ohne Fehler, Warnungen begründet; keine offenen Begriffe; Fertig-Kriterien aus `user-stories`; API-Vertrag deckt alle exponierten Operationen ab; Architekturdokumentation aktuell |
| 3. UX | `/design-ux <Kontext> <Operation>` | `konzeption/ux/<kontext>/ux.md`, Spezifikation und Entwurf der Operation | Fertig-Kriterien aus `ux-design`; Sprachprüfung ohne Fehler; `ux.md` und Spezifikation vom Menschen freigegeben |
| 4. Implement | `/implement-slice <Kontext> <Operation>` | vertikaler Slice durch alle Rollen des Stacks | Tests grün; Architekturprüfung grün; Sprachprüfung ohne Fehler; die Akzeptanztests der Story werden ausgeführt und sind grün, mit Rolle `systemtest` auch gegen das Gesamtsystem; Oberfläche entspricht der UX-Spezifikation; jede geprüfte Invariante hat einen Test |
| 5. Verify | `/verify` | Prüfbericht | Projekt-Layout, Validator, Sprachprüfung, Architekturdokumentation aktuell, Build, Tests und Architekturprüfung aller Bindings grün; Review ohne offene Muss-Befunde |

**Phase UX** läuft je Operation, unmittelbar vor deren Slice, und im Dialog mit dem Menschen statt in einem Agent. Sie entfällt für Operationen, die nur über Ports mit `actor: system` laufen, und für Projekte ohne Rolle `frontend`.

Phasen dürfen iterieren: Zeigt UX oder Implementierung eine Modelllücke, **zuerst das Modell ändern** (Phase 2), dann den Code. Das Modell ist die Quelle der Wahrheit, UX-Spezifikation und Code folgen ihm. Zeigt die Implementierung eine **UX-Lücke** (fehlender Zustand, unklarer Ablauf), zuerst die Spezifikation in Phase 3 ändern und neu freigeben.

## Vertikaler Slice
Ein Slice ist **eine** Operation eines Driving Ports (Command oder Query), durchgängig umgesetzt: Domäne → Anwendungsfall → Driven Adapter → API → Frontend, mit Tests auf jeder Ebene und, falls der Stack eine Rolle `systemtest` hat, dem Systemtest der Story. Slices sind die Einheit für Planung, Review und Commit.

## Rollen (Agents dieses Plugins)
- **domain-modeler**: arbeitet Modelle aus und prüft sie (Phase 2)
- **implementer**: setzt einen Slice für genau eine Stack-Rolle um (Phase 4)
- **reviewer**: prüft gegen Modell, Methodik, Vertrag und UX-Spezifikation (Phasen 4 und 5), ändert selbst nichts

## Regeln für jede Phase
1. Vorher `fabric.yaml` lesen.
2. Die in `method` gelisteten Skills sind maßgeblich für *wie modelliert und strukturiert* wird, das Binding für *wie es im Stack aussieht*.
3. Entscheidungen, die vom Standard abweichen, als ADR unter `konzeption/docs/decisions/` festhalten.
4. Die Policy `fabric-method:ubiquitous-language` gilt in jeder Phase und unabhängig von der Liste `method`. „Sprachprüfung“ meint ihr Prüfskript. Über neue, geänderte und verbotene Begriffe entscheidet der Mensch.
5. `fabric-method:ux-design` gilt unabhängig von der Liste `method`, sobald der Stack eine Rolle `frontend` hat. Über die Freigabe entscheidet der Mensch, Agents setzen `status: freigegeben` nie.
6. `fabric-method:user-stories` gilt unabhängig von der Liste `method`: Nach der Analyse hat jede Operation eine Story mit Akzeptanztests. Ändert sich das Modell, folgen Story und Tests.
7. Jeden Schritt und jede Entscheidung von Mensch und Claude gemäß `fabric-process:decision-log` unter `protokolle/` festhalten. Das übernimmt die Hauptsession, auch für die Ergebnisse der Agents.
8. `fabric-method:architecture-docs` gilt unabhängig von der Liste `method`: `konzeption/docs/architektur/` wird aus dem Modell erzeugt, nie von Hand geändert und mit der Modelländerung zusammen committet. „Architekturdokumentation aktuell“ meint ihr Skript mit `--check`.
9. Commits pro Slice mit Nachricht `<kontext>: <Operation>`.

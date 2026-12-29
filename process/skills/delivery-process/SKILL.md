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
  frontend:                     # Hauptoberfläche
    binding: <binding>
    path: umsetzung/frontend
    options: { ... }
  frontend-<name>:              # optional, beliebig oft: weitere Oberfläche, <name> in kebab-case
    binding: <binding>
    path: umsetzung/frontend-<name>
    options: { ... }
  systemtest:                   # optional: Akzeptanztests gegen das Gesamtsystem
    binding: <binding>
    path: umsetzung/e2e
    options: { ... }
```

**Binding auflösen:** Für `stack.<eintrag>.binding: X` den Skill `X` aus dem Plugin `tech-X` laden. Ist das Plugin nicht installiert, abbrechen und darauf hinweisen. Nichts aus dem Gedächtnis improvisieren.

**Stack-Einträge und Rollen:** Die Schlüssel unter `stack` sind die Stack-Einträge. `backend`, `frontend` und `systemtest` tragen die gleichnamige Rolle, jeder Eintrag `frontend-<name>` trägt die Rolle `frontend`. Wo der Prozess „je Rolle“ arbeitet (Implementer, Berichte, Slice-Stand, Prüfläufe), meint er **je Stack-Eintrag**.

**Mehrere Oberflächen:** Jeder Eintrag der Rolle `frontend` ist eine **Oberfläche**: `frontend` die Hauptoberfläche, `frontend-<name>` eine weitere (z. B. für ein anderes Gerät). Alle Oberflächen nutzen dasselbe Modell und denselben API-Vertrag. Jede hat ihre eigene UX-Spezifikation, ihr eigenes Binding und ihren eigenen Code.
- Die Hauptoberfläche bietet jede Operation mit menschlichem Akteur an, außer in einem Kontext nur für eine weitere Oberfläche (siehe unten). Eine weitere Oberfläche bietet nur an, was ihre `ux.md` einer Seite zuordnet. Für alle anderen Operationen ist ihr Eintrag im Slice `entfaellt`.
- Eine weitere Oberfläche kann später hinzukommen, auch für längst umgesetzte Operationen: Eintrag in `fabric.yaml` ergänzen, mit `/design-ux <Kontext> <Operation> <name>` abstimmen, dann `/implement-slice <Kontext> <Operation>`. Der Slice setzt am Stand fort und baut nur den neuen Eintrag.
- Ein Systemtest läuft gegen die Hauptoberfläche.

**Kontext nur auf einer weiteren Oberfläche:** Gibt es einen Kontext nur auf einem bestimmten Gerät, hält ein ADR das fest und nennt den Stack-Eintrag. UX-Spezifikationen gibt es dann nur unter `konzeption/ux/<kontext>/<name>/`. `frontend` ist in jedem Slice dieses Kontexts `entfaellt`.

**Kontext ohne Backend:** Lebt ein Kontext ganz auf dem Gerät, hat `umsetzung/contracts/openapi/<kontext>.yaml` keine Pfade, und ein ADR begründet das. Die Oberfläche trägt dann die Fachregeln selbst, ihr Binding muss das anbieten (Abschnitt „Struktur-Mapping“). `backend` ist in jedem Slice dieses Kontexts `entfaellt`, ebenso `systemtest`. Dass der Vertrag alle exponierten Operationen abdeckt, gilt mit der Begründung im ADR als erfüllt.

## Projekt-Layout

```
fabric.yaml
CLAUDE.md
konzeption/
├── domain/                         # Fachlichkeit, technikfrei (Skill domain-model)
├── stories/<kontext>/<operation>/  # User Story und Akzeptanztests (Skill user-stories)
├── ux/<kontext>/                   # abgestimmte Bedienung der Hauptoberfläche: Seiten, Spezifikationen, Entwürfe (Skill ux-design)
│   └── <name>/                     # dasselbe für die weitere Oberfläche frontend-<name>
└── docs/
    ├── architektur/                # Kontextdiagramm und Bausteinsichten, aus dem Modell erzeugt (Skill architecture-docs)
    └── decisions/                  # Architekturentscheidungen (ADR), nummeriert
umsetzung/
├── contracts/openapi/              # API-Verträge, aus dem Modell abgeleitet (Skill rest-api-contract)
├── backend/                        # Code des Backend-Bindings (stack.backend.path)
├── frontend/                       # Code des Frontend-Bindings (stack.frontend.path)
├── frontend-<name>/                # Code einer weiteren Oberfläche (stack.frontend-<name>.path)
└── e2e/                            # optional: Systemtests (stack.systemtest.path)
protokolle/                         # Schritte und Entscheidungen je Tag (Skill decision-log)
berichte/                           # Berichte der Agents und Stand je Slice (Abschnitt „Berichte und Slice-Stand“)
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
| 3. UX | `/design-ux <Kontext> <Operation> [Oberfläche]` | `ux.md`, Spezifikation und Entwurf der Operation im UX-Verzeichnis der Oberfläche | Fertig-Kriterien aus `ux-design`; Sprachprüfung ohne Fehler; `ux.md` und Spezifikation vom Menschen freigegeben |
| 4. Implement | `/implement-slice <Kontext> <Operation>` | vertikaler Slice durch alle Einträge des Stacks | Tests grün; Architekturprüfung grün; Sprachprüfung ohne Fehler; die Akzeptanztests der Story werden ausgeführt und sind grün, mit Rolle `systemtest` auch gegen das Gesamtsystem; jede Oberfläche entspricht ihrer UX-Spezifikation; jede geprüfte Invariante hat einen Test |
| 5. Verify | `/verify` | Prüfbericht | Projekt-Layout, Validator, Sprachprüfung, Architekturdokumentation aktuell, Build, Tests und Architekturprüfung aller Bindings grün; Review ohne offene Muss-Befunde |

**Phase UX** läuft je Operation und Oberfläche, unmittelbar vor deren Slice, und im Dialog mit dem Menschen statt in einem Agent. Sie entfällt für Operationen, die nur über Ports mit `actor: system` laufen, für Projekte ohne Rolle `frontend` und für eine weitere Oberfläche, die die Operation nicht anbietet.

Phasen dürfen iterieren: Zeigt UX oder Implementierung eine Modelllücke, **zuerst das Modell ändern** (Phase 2), dann den Code. Das Modell ist die Quelle der Wahrheit, UX-Spezifikation und Code folgen ihm. Zeigt die Implementierung eine **UX-Lücke** (fehlender Zustand, unklarer Ablauf), zuerst die Spezifikation in Phase 3 ändern und neu freigeben.

## Berichte und Slice-Stand
Phasen übergeben ihre Ergebnisse über **Dateien**, nicht über den Gesprächsverlauf. Jede Phase kann deshalb in einer frischen Session beginnen. Die fachlichen Ergebnisse stehen unter `konzeption/` und `umsetzung/`, alles Übrige unter `berichte/`:

```
berichte/
├── <kontext>/design.md                 # domain-modeler
├── <kontext>/gate-design.md            # gate-checker, Phase Design
├── <kontext>/<operation>/status.yaml   # Stand des Slice, schreibt nur die Hauptsession
├── <kontext>/<operation>/<eintrag>.md  # implementer, je Stack-Eintrag (backend.md, frontend.md, frontend-<name>.md, systemtest.md)
├── <kontext>/<operation>/gate.md       # gate-checker, Phase Implement
├── <kontext>/<operation>/review.md     # reviewer
└── verify/                             # /verify: gate.md und review.md
```

`<kontext>` und `<operation>` werden wie unter `konzeption/stories/` geschrieben. Die Dateien werden versioniert und mit dem Slice committet. Jeder Lauf **ersetzt** seinen Bericht, der dauerhafte Nachweis ist das Protokoll.

**Bericht eines Agents:**

```markdown
---
agent: implementer            # domain-modeler | implementer | gate-checker | reviewer
rolle: backend                # nur implementer: sein Stack-Eintrag
kontext: verleih
operation: MediumAusleihen    # entfällt bei Berichten je Kontext oder Projekt
datum: 2026-03-14
ergebnis: fertig              # fertig | luecke | abgebrochen; gate-checker: gruen | rot; reviewer: bestanden | muss-befunde
---
## Geänderte Dateien
## Prüfungen
| Prüfung | Ergebnis | Details |
|---|---|---|
## Entscheidungen und Annahmen
| Wer | Entscheidung | Alternativen | Grund |
|---|---|---|---|
## Lücken
```

Leere Abschnitte weglassen. `Wer` ist `Claude` oder `Claude (Annahme)`. Unter „Lücken“ steht jede Modell- oder UX-Lücke mit einem Vorschlag, beim domain-modeler stehen dort offene Begriffe und zurückgesetzte UX-Freigaben. Der reviewer schreibt statt „Lücken“ die Abschnitte „Muss“, „Soll“ und „Kann“. Fehlgeschlagene Prüfungen nennen unter „Details“ die entscheidenden Zeilen der Ausgabe, nicht die ganze Ausgabe.

Ein Agent **antwortet nur** mit dem Pfad seines Berichts, dem `ergebnis` und einem Satz. Die Hauptsession liest aus dem Bericht, was sie braucht, und übernimmt die Entscheidungen ins Protokoll. Ein Hook stellt sicher, dass reviewer und gate-checker mit ihren Schreibwerkzeugen nur ihren Bericht schreiben. Schreibzugriffe über Befehle erkennt er nicht, dafür gilt die Anweisung der Agents.

**Stand eines Slice** (`status.yaml`):

```yaml
kontext: verleih
operation: MediumAusleihen
rollen:                       # eine Zeile je Stack-Eintrag
  backend: fertig             # offen | fertig | luecke | entfaellt
  frontend: offen
  frontend-<name>: entfaellt  # weitere Oberfläche, bietet die Operation nicht an
  systemtest: entfaellt
review: offen                 # offen | muss-befunde | bestanden
gate: offen                   # offen | erfuellt
offen:                        # was vor dem Weiterarbeiten zu klären oder zu beheben ist
  - art: modellluecke         # modellluecke | ux-luecke | muss-befund | pruefung
    text: <ein Satz>
    bericht: backend.md
aktualisiert: 2026-03-14
```

`/implement-slice` legt die Datei an, schreibt sie nach jedem Agent fort und setzt mit einer vorhandenen Datei dort fort, wo sie steht. Fehlt darin ein Stack-Eintrag, etwa eine später ergänzte Oberfläche, kommt er mit `offen` hinzu, und `review` und `gate` gehen zurück auf `offen`. Ein erledigter Eintrag unter `offen` wird entfernt. Die Phasen Discover, Design und UX brauchen keine Statusdatei: Ihr Stand steht in Glossar, `notes.md`, dem Status der UX-Spezifikation und den Prüfskripten.

## Vertikaler Slice
Ein Slice ist **eine** Operation eines Driving Ports (Command oder Query), durchgängig umgesetzt: Domäne → Anwendungsfall → Driven Adapter → API → jede Oberfläche, die sie anbietet, mit Tests auf jeder Ebene und, falls der Stack eine Rolle `systemtest` hat, dem Systemtest der Story. Slices sind die Einheit für Planung, Review und Commit.

## Rollen (Agents dieses Plugins)
- **domain-modeler**: arbeitet Modelle aus und prüft sie (Phase 2)
- **implementer**: setzt einen Slice für genau einen Stack-Eintrag um (Phase 4)
- **gate-checker**: führt die Prüfläufe eines Gates aus (Phasen 2, 4 und 5), bewertet und ändert nichts
- **reviewer**: prüft gegen Modell, Methodik, Vertrag und UX-Spezifikation (Phasen 4 und 5), ändert außer seinem Bericht nichts

## Regeln für jede Phase
1. Vorher `fabric.yaml` lesen.
2. Die in `method` gelisteten Skills sind maßgeblich für *wie modelliert und strukturiert* wird, das Binding für *wie es im Stack aussieht*.
3. Entscheidungen, die vom Standard abweichen, als ADR unter `konzeption/docs/decisions/` festhalten.
4. Die Policy `fabric-method:ubiquitous-language` gilt in jeder Phase und unabhängig von der Liste `method`. „Sprachprüfung“ meint ihr Prüfskript. Über neue, geänderte und verbotene Begriffe entscheidet der Mensch.
5. `fabric-method:ux-design` gilt unabhängig von der Liste `method`, sobald der Stack eine Rolle `frontend` hat, und für jede Oberfläche. Über die Freigabe entscheidet der Mensch, Agents setzen `status: freigegeben` nie.
6. `fabric-method:user-stories` gilt unabhängig von der Liste `method`: Nach der Analyse hat jede Operation eine Story mit Akzeptanztests. Ändert sich das Modell, folgen Story und Tests.
7. Jeden Schritt und jede Entscheidung von Mensch und Claude gemäß `fabric-process:decision-log` unter `protokolle/` festhalten. Das übernimmt die Hauptsession, auch für die Entscheidungen aus den Berichten der Agents.
8. `fabric-method:architecture-docs` gilt unabhängig von der Liste `method`: `konzeption/docs/architektur/` wird aus dem Modell erzeugt, nie von Hand geändert und mit der Modelländerung zusammen committet. „Architekturdokumentation aktuell“ meint ihr Skript mit `--check`.
9. Commits pro Slice mit Nachricht `<kontext>: <Operation>`.
10. Agents schreiben ihr Ergebnis als Bericht unter `berichte/` und antworten kurz. Lange Ausgaben von Build und Tests gehören nicht in die Hauptsession, Prüfläufe übernimmt der Agent gate-checker.

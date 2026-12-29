# ai-fabric: KI-Fabrik für DDD-Softwaresysteme

Eine Sammlung von Claude-Code-Plugins, die **Prozess**, **Methodik** und **Technik** strikt trennen. Die **Fachlichkeit** liegt nicht hier, sondern als Daten im jeweiligen Projekt.

```
            ┌──────────────────────────────┐
            │  fabric-process              │  Phasen, Gates, Agents, Commands
            └──────────────┬───────────────┘
                           │ steuert
            ┌──────────────▼───────────────┐
            │  fabric-method               │  DDD, Ports & Adapters,
            │  (technikfrei)               │  Modell-Schema, Validator, REST-Konventionen
            └──────┬───────────────▲───────┘
         erzeugt   │               │ Vertrag (tech-binding-contract.md)
            ┌──────▼──────┐   ┌────┴──────────────────────────┐
 Projekt:   │ Modell      │──▶│ tech-java-spring, tech-angular,│ ──▶ Code
            │ API-Vertrag │   │ tech-flutter, tech-wear-compose│
            │ UX          │   │ tech-playwright                │
            └─────────────┘   └───────────────────────────────┘
```

| Plugin | Inhalt | Kennt |
|---|---|---|
| `fabric-process` | Skills `delivery-process`, `decision-log` (Projektprotokoll); Agents `domain-modeler`, `implementer`, `gate-checker`, `reviewer`; Commands `/discover`, `/design-context`, `/design-ux`, `/implement-slice`, `/verify`; Hooks sichern das Protokoll ab, prüfen beim Sitzungsstart das Projekt-Layout und lassen `reviewer` und `gate-checker` nur ihren Bericht schreiben | Methodik-Artefakte, `fabric.yaml` |
| `fabric-method` | Skills `ddd-strategic`, `ddd-tactical`, `ubiquitous-language` (Policy, Prüfskript), `ports-adapters`, `domain-model` (Schema, Validator, Binding-Vertrag), `rest-api-contract`, `ux-design` (Seiten, Bedienung, Entwürfe), `user-stories` (Stories mit Gherkin-Akzeptanztests), `architecture-docs` (erzeugte Architekturdokumentation); Hooks validieren jedes geschriebene `model.yaml`, erzeugen daraus die Dokumentation neu und prüfen jede geschriebene Datei auf verbotene Begriffe | nichts |
| `tech-<binding>` (Rollen backend, frontend, systemtest) | ein Skill `<binding>`, der alle 8 Abschnitte des Binding-Vertrags beantwortet, plus Vorlagen für Architekturprüfung und Akzeptanztests | Methodik |

## Ein Projekt an die Fabrik anschließen

Im Projekt drei Dateien anlegen:

1. **`fabric.yaml`**: Stack und Methodik wählen (Format im Skill `delivery-process`)
2. **`.claude/settings.json`**: Marketplace und Plugins aktivieren:
   ```json
   {
     "extraKnownMarketplaces": {
       "ai-fabric": { "source": { "source": "directory", "path": "/pfad/zu/ai-fabric" } }
     },
     "enabledPlugins": {
       "fabric-process@ai-fabric": true,
       "fabric-method@ai-fabric": true,
       "tech-java-spring@ai-fabric": true,
       "tech-angular@ai-fabric": true
     }
   }
   ```
   Sobald die Fabrik in einem Git-Remote liegt, `"source": "directory"` durch `"source": "git"` mit `"url"` ersetzen.
3. **`CLAUDE.md`**: kurzer Verweis auf `fabric.yaml` und den Prozess

Dann `/discover` starten. Alles unter `konzeption/domain/` entsteht im Dialog. `/design-context` legt außerdem je Operation eine User Story mit Gherkin-Akzeptanztests unter `konzeption/stories/<kontext>/<operation>/` an.

**Reihenfolge:** `/discover` → `/design-context` → je Operation `/design-ux` und `/implement-slice` → `/verify`. In `/design-ux` stimmst du die Bedienung anhand klickbarer Entwürfe ab. Ohne deine Freigabe baut die Fabrik keine Oberfläche. Das Ergebnis liegt unter `konzeption/ux/<kontext>/`.

**Architekturdokumentation:** Unter `konzeption/docs/architektur/` liegen Kontextdiagramm, Bausteinsicht Ebene 0 und je Bounded Context eine Bausteinsicht mit Kernklassen und allen Ports. Sie wird aus dem Modell erzeugt und bei jeder Modelländerung aktualisiert. Nicht von Hand ändern. Für ein bestehendes Projekt einmal das Skript unter „Prüfen“ ohne `--check` ausführen.

**Verzeichnisstruktur:** In jedem Projekt gleich und nicht konfigurierbar. Im Root bleiben nur `fabric.yaml`, `CLAUDE.md`, `README.md`, `protokolle/` und `berichte/`.

| Verzeichnis | Inhalt |
|---|---|
| `konzeption/` | `domain/`, `stories/`, `ux/`, `docs/` |
| `umsetzung/` | `contracts/`, `backend/`, `frontend/`, `e2e/` (Systemtests, optional) |

`check_layout.py` prüft das bei jedem Sitzungsstart und in `/verify`.

**Bestehendes Projekt umstellen:**
1. Laufende Server beenden, dann im Projekt-Root (nur vorhandene Verzeichnisse nennen):
   ```bash
   mkdir -p konzeption umsetzung
   git mv domain docs stories ux konzeption/
   git mv contracts backend frontend e2e umsetzung/
   ```
2. In `fabric.yaml` jedem `path` `umsetzung/` voranstellen.
3. Pfade in `.gitignore`, `CLAUDE.md`, `README.md`, Notizen und Kommentaren nachziehen. Verweise aus dem Code auf die Stories lauten jetzt `../../konzeption/stories/...`. Verweise zwischen Verzeichnissen innerhalb von `umsetzung/` bleiben gleich.
4. Bleiben im Root ignorierte Reste (Build-Ergebnisse, installierte Pakete) zurück, diese entfernen und neu erzeugen.
5. Architekturdokumentation neu erzeugen, dann `/verify`. Alte Protokolleinträge bleiben unverändert.

**Protokoll:** Jeder Schritt und jede Entscheidung, deine wie die von Claude, steht mit Alternativen und Grund in `protokolle/<Datum>.md` im Projekt. Das gilt automatisch, sobald `fabric-process` aktiv ist und eine `fabric.yaml` existiert. Dieses Repo führt selbst ein Protokoll, der Hook ist dafür in `.claude/settings.json` eingebunden.

**Berichte:** Agents schreiben ihr Ergebnis nach `berichte/` und antworten der Hauptsession nur kurz. Je Slice hält `berichte/<kontext>/<operation>/status.yaml` den Stand fest. Du kannst deshalb zwischen den Phasen und auch mitten in einem Slice mit `/clear` oder in einer neuen Sitzung weitermachen: `/implement-slice` setzt am Stand fort. Bestehende Projekte brauchen keine Umstellung, das Verzeichnis entsteht mit dem nächsten Lauf.

**Systemtests:** In `fabric.yaml` die Rolle `systemtest` mit `binding: playwright` eintragen und `tech-playwright@ai-fabric` aktivieren. Dann laufen die Akzeptanztests je Slice auch im Browser gegen das Gesamtsystem.

**App statt Browser:** `stack.frontend.binding: flutter` und `tech-flutter@ai-fabric` aktivieren. Das Binding führt die Akzeptanztests selbst an der Oberfläche aus und hält auf Wunsch der UX-Spezifikation einen lokalen Bestand für die Nutzung ohne Verbindung. Ein Systemtest-Binding für Apps gibt es noch nicht.

**Zweite Oberfläche:** Neben `stack.frontend` einen Eintrag `stack.frontend-<name>` mit eigenem Binding und `path: umsetzung/frontend-<name>` anlegen, etwa `frontend-uhr` mit `binding: wear-compose` und `tech-wear-compose@ai-fabric` für eine Uhren-App (Wear OS). Die Oberfläche bekommt ihre eigene UX-Spezifikation unter `konzeption/ux/<kontext>/<name>/` (`/design-ux <Kontext> <Operation> <name>`) und bietet nur an, was ihre `ux.md` nennt. `/implement-slice` baut sie mit, auch nachträglich für schon umgesetzte Operationen.

**Anderer Stack:** in `fabric.yaml` das Binding tauschen und das Plugin aktivieren. **Andere Domäne:** neues Projekt mit denselben drei Dateien.

## Ein neues Technik-Binding bauen

1. `tech/<binding>/.claude-plugin/plugin.json` und `tech/<binding>/skills/<binding>/SKILL.md` anlegen.
2. Die SKILL.md beantwortet **alle** Abschnitte aus `method/skills/domain-model/tech-binding-contract.md`, unter denselben Überschriften.
3. Eine Vorlage für die automatische Architekturprüfung unter `templates/` mitliefern.
4. In `.claude-plugin/marketplace.json` eintragen.
5. `scripts/check-layering.sh` ausführen.

## Prüfen

```bash
scripts/check-layering.sh                                                    # Schichtregeln der Fabrik
python3 process/skills/delivery-process/scripts/check_layout.py <projekt>       # Verzeichnisstruktur
python3 method/skills/domain-model/scripts/validate_model.py <projekt>/konzeption/domain/contexts
python3 method/skills/ubiquitous-language/scripts/check_language.py <projekt>  # Fachsprache gegen das Glossar
python3 method/skills/architecture-docs/scripts/generate_docs.py --check <projekt>  # Architekturdokumentation aktuell?
claude plugin validate .                                                     # Plugin- und Marketplace-Manifeste
```

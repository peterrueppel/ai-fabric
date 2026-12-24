# ai-fabric: Regeln für die Arbeit an der Fabrik

Dieses Repo enthält die KI-Fabrik als Claude-Code-Plugin-Marketplace (siehe README.md). Es enthält **keine** Fachdomäne und keinen Anwendungscode.

## Schichtregeln (nicht verletzen)
- `method/` und `process/` sind **technikfrei**: keine Sprachen, Frameworks oder Build-Werkzeuge nennen. Platzhalter wie `<binding>` verwenden.
- Nichts in `method/`, `process/` oder `tech/` nennt eine konkrete Fachdomäne eines Projekts. Beispiele in der Methodik stammen aus einer neutralen Beispieldomäne (Bibliothek).
- `tech/<binding>/` nennt kein anderes Binding und beantwortet alle Abschnitte von `method/skills/domain-model/tech-binding-contract.md`.
- Der Prozess spricht Skills nur über ihre Plugin-Namen an (`fabric-method:ddd-tactical`, `tech-<binding>:<binding>`).
- Ein Plugin referenziert keine Dateien außerhalb seines eigenen Verzeichnisses (Plugins werden einzeln installiert).

## Änderungen am Modell-Schema
`method/skills/domain-model/schema/domain-model.schema.json` ist der Vertrag aller Bindings. Bei Änderungen:
1. Validator (`scripts/validate_model.py`) nachziehen,
2. `tech-binding-contract.md` und alle Bindings auf Auswirkungen prüfen,
3. bei inkompatiblen Änderungen `schemaVersion` erhöhen,
4. `version` in den betroffenen `plugin.json` erhöhen.

## Protokoll
Schritte und Entscheidungen an der Fabrik in `protokolle/<Datum>.md` festhalten, Format und Regeln in `process/skills/decision-log/SKILL.md`. Vor dem Commit schreiben. Ein Hook in `.claude/settings.json` erinnert daran.

## Vor jedem Commit
```bash
scripts/check-layering.sh
claude plugin validate .
```

Sprache der Skills und Dokumente: Deutsch. Bezeichner im Modell: ASCII ohne Umlaute.

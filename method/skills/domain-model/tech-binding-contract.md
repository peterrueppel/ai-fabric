# Vertrag für Technik-Bindings

Ein Technik-Binding ist ein Plugin `tech-<binding>` mit einem Skill `<binding>`. Es übersetzt das neutrale Domänenmodell in Code für genau einen Stack. Damit Bindings austauschbar sind, **muss jedes Binding alle Abschnitte dieses Vertrags beantworten**, und zwar in seiner SKILL.md unter denselben Überschriften.

Ein Binding hat eine Rolle:
- **backend**: setzt Domäne, Anwendung und Adapter eines Kontexts um.
- **frontend**: setzt eine Benutzungsoberfläche um, die die Driving Ports des Backends über den API-Vertrag nutzt. Sie läuft im Browser oder als installierte Anwendung auf einem Gerät.
  Ein Projekt kann mehrere Oberflächen haben: den Stack-Eintrag `frontend` (Hauptoberfläche) und weitere Einträge `frontend-<name>`, jede mit eigenem Binding, eigenem `path` und eigenen `options`. Ein Binding der Rolle frontend liest diese Angaben aus dem Eintrag, unter dem es steht. Wo ein Binding `stack.frontend` schreibt, ist dieser Eintrag gemeint. Die UX-Spezifikation einer weiteren Oberfläche liegt unter `konzeption/ux/<kontext>/<name>/`. Sie bietet nur die Operationen an, die ihre `ux.md` einer Seite zuordnet.
- **systemtest**: führt die Akzeptanztests gegen das laufende Gesamtsystem aus. Es beantwortet dieselben Abschnitte, bezogen auf den Testcode: Werte in Szenarien (1), Ablage von Schritten und Seiten (2), Trennung vom Anwendungscode (3), Schnitt nach Kontexten (4), Nutzung des Vertrags (5).

## 1. Typ-Mapping (Pflicht für alle Rollen)
Für jeden primitiven Typ (`string`, `text`, `integer`, `decimal`, `boolean`, `date`, `time`, `datetime`, `duration`, `uuid`) und für `list<...>`, Enum, Value Object, Identity und Read Model angeben, worauf er abgebildet wird.

## 2. Struktur-Mapping
Tabelle: Modellelement → Ort im Code (Verzeichnis/Paket) → Konstrukt.
- backend: Aggregate, Entity, Value Object, Identity, Enum, Invariante, Command, Event, fachlicher Fehler, Domain Service, Read Model, Query, Driving Port, Driven Port (repository/gateway/publisher), Driving Adapter (API, Event-Konsument), Driven Adapter.
- frontend: Read Model, Command-Parameter, Driving Port (als Port im Frontend), HTTP-Adapter, Seiten und Komponenten. Welche Seiten es gibt und welche Operationen sie vereinen, bestimmt die UX-Spezifikation der Oberfläche (`ux.md`, Skill `ux-design`), nicht das Binding.
- frontend, **lokaler Bestand**: Verlangt die UX-Spezifikation Operationen, die ohne Verbindung zum Backend nutzbar sind, gibt das Binding an, wo der lokale Bestand der Read Models, die Warteschlange noch nicht übertragener Commands und der Abgleich liegen. Der Bestand ist ein Driven Port des Frontends, der Abgleich ein Anwendungsfall. Fachregeln setzt weiterhin das Backend durch: Ein beim Abgleich abgelehnter Command wird so gezeigt, wie es die UX-Spezifikation vorgibt. Ein Binding ohne lokalen Bestand sagt das ausdrücklich.
- frontend, **Kontext ohne Backend**: Lebt ein Kontext ganz auf dem Gerät (API-Vertrag ohne Pfade, im Projekt per ADR begründet), trägt die Oberfläche Domäne und Anwendungsfälle selbst. Das Binding gibt dann auch an, wo Aggregate, Invarianten, Domain Services, Events, Anwendungsfälle, Driven Ports und ihre Adapter liegen. Ein Binding, das das nicht anbietet, sagt das ausdrücklich.

## 3. Abhängigkeitsregel und ihre Durchsetzung
Wie die Regeln aus dem Skill `ports-adapters` in diesem Stack **automatisch geprüft** werden (Architekturtest oder Lint-Regel), mit einer Vorlage, die das Binding mitliefert. Ein Binding ohne automatische Prüfung erfüllt den Vertrag nicht.

## 4. Integration zwischen Kontexten
- backend: wie `integration.publishes` und `integration.consumes` umgesetzt werden (Standard: modularer Monolith, In-Process-Events). Wo die Published Language liegt und dass andere Kontexte nur darauf zugreifen dürfen.
- frontend: entfällt, stattdessen: Schnitt der Oberfläche nach Kontexten. Innerhalb eines Kontexts gilt der Seitenschnitt der UX-Spezifikation.

## 5. API-Vertrag
Den Vertrag aus dem Skill `rest-api-contract` (`umsetzung/contracts/openapi/<kontext>.yaml`):
- backend: **implementiert** ihn exakt, fachliche Fehler werden zu Problem Details.
- frontend: **konsumiert** ihn, DTO-Typen werden aus ihm abgeleitet. Für einen Kontext ohne Backend hat er keine Pfade, dann gibt es weder DTO-Typen noch HTTP-Adapter.

## 6. Tests
Welche Testarten auf welcher Ebene (Domäne ohne Framework, Anwendungsfall mit Fake-Ports, Adapter-Integrationstests, API-Vertragstest), Testnamen in der Fachsprache. Jede Invariante (`INV-n`) und jeder `failsWith`-Fehler bekommt mindestens einen Test, dessen Name oder Kommentar die ID nennt. Im frontend sind auch die Zustände und Fehler der UX-Spezifikation Testfälle, mit lokalem Bestand auch der Abgleich (übertragen, abgelehnt, Verbindung bricht ab).

**Akzeptanztests** (`konzeption/stories/<kontext>/<operation>/acceptance-tests/*.feature`, Skill `user-stories`):
- backend: führt die Feature-Dateien **unverändert und an ihrem Ablageort** an den Driving Ports aus, als Teil des Befehls **test**. Es laufen die Stories der umgesetzten Operationen. Undefinierte Schritte, fehlgeschlagene Szenarien und eine Auswahl ohne Szenarien lassen den Lauf scheitern. Das Binding nennt Werkzeug, Vorlage, Ablage der Schrittdefinitionen und wie eine Story in den Lauf aufgenommen wird.
- frontend: gibt an, ob und wie es die Feature-Dateien ausführt. Es laufen die Stories der Operationen, die diese Oberfläche umsetzt. In einem Kontext ohne Backend führt es sie immer aus, und zwar gegen die echten Anwendungsfälle: Nur so ist geprüft, dass die Fachregeln gelten.
- systemtest: führt dieselben Feature-Dateien unverändert gegen das Gesamtsystem aus.

## 7. Projektgerüst und Befehle
Wie ein leeres Projekt angelegt wird und die Befehle für **build**, **test**, **architekturprüfung** und **start**. Der Prozess ruft diese Befehle in der Phase `verify` auf.

Für Systemtests zusätzlich:
- backend: Befehl **start für Systemtests** (wählbarer Port) und ein **Systemtest-Modus**, der den Bestand zurücksetzen und bei Bedarf die Uhr stellen lässt. Außerhalb dieses Modus gibt es diese Zugänge nicht.
- frontend: Befehl **start für Systemtests** mit wählbarer Backend-Adresse und, falls die Oberfläche über einen Port ausgeliefert wird, wählbarem Port.

## 8. Optionen
Welche Schlüssel das Binding unter `stack.<rolle>.options` in `fabric.yaml` versteht (z. B. Versionen, Basispaket, Persistenz) und ihre Standardwerte.

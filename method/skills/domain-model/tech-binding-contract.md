# Vertrag für Technik-Bindings

Ein Technik-Binding ist ein Plugin `tech-<binding>` mit einem Skill `<binding>`. Es übersetzt das neutrale Domänenmodell in Code für genau einen Stack. Damit Bindings austauschbar sind, **muss jedes Binding alle Abschnitte dieses Vertrags beantworten**, und zwar in seiner SKILL.md unter denselben Überschriften.

Ein Binding hat eine Rolle:
- **backend**: setzt Domäne, Anwendung und Adapter eines Kontexts um.
- **frontend**: setzt eine Benutzungsoberfläche um, die die Driving Ports des Backends über den API-Vertrag nutzt.

## 1. Typ-Mapping (Pflicht für alle Rollen)
Für jeden primitiven Typ (`string`, `text`, `integer`, `decimal`, `boolean`, `date`, `time`, `datetime`, `duration`, `uuid`) und für `list<...>`, Enum, Value Object, Identity und Read Model angeben, worauf er abgebildet wird.

## 2. Struktur-Mapping
Tabelle: Modellelement → Ort im Code (Verzeichnis/Paket) → Konstrukt.
- backend: Aggregate, Entity, Value Object, Identity, Enum, Invariante, Command, Event, fachlicher Fehler, Domain Service, Read Model, Query, Driving Port, Driven Port (repository/gateway/publisher), Driving Adapter (API, Event-Konsument), Driven Adapter.
- frontend: Read Model, Command-Parameter, Driving Port (als Port im Frontend), HTTP-Adapter, Seiten und Komponenten. Welche Seiten es gibt und welche Operationen sie vereinen, bestimmt die UX-Spezifikation (`ux/<kontext>/ux.md`, Skill `ux-design`), nicht das Binding.

## 3. Abhängigkeitsregel und ihre Durchsetzung
Wie die Regeln aus dem Skill `ports-adapters` in diesem Stack **automatisch geprüft** werden (Architekturtest oder Lint-Regel), mit einer Vorlage, die das Binding mitliefert. Ein Binding ohne automatische Prüfung erfüllt den Vertrag nicht.

## 4. Integration zwischen Kontexten
- backend: wie `integration.publishes` und `integration.consumes` umgesetzt werden (Standard: modularer Monolith, In-Process-Events). Wo die Published Language liegt und dass andere Kontexte nur darauf zugreifen dürfen.
- frontend: entfällt, stattdessen: Schnitt der Oberfläche nach Kontexten. Innerhalb eines Kontexts gilt der Seitenschnitt der UX-Spezifikation.

## 5. API-Vertrag
Den Vertrag aus dem Skill `rest-api-contract` (`contracts/openapi/<kontext>.yaml`):
- backend: **implementiert** ihn exakt, fachliche Fehler werden zu Problem Details.
- frontend: **konsumiert** ihn, DTO-Typen werden aus ihm abgeleitet.

## 6. Tests
Welche Testarten auf welcher Ebene (Domäne ohne Framework, Anwendungsfall mit Fake-Ports, Adapter-Integrationstests, API-Vertragstest), Testnamen in der Fachsprache. Jede Invariante (`INV-n`) und jeder `failsWith`-Fehler bekommt mindestens einen Test, dessen Name oder Kommentar die ID nennt. Im frontend sind auch die Zustände und Fehler der UX-Spezifikation Testfälle.

## 7. Projektgerüst und Befehle
Wie ein leeres Projekt angelegt wird und die Befehle für **build**, **test**, **architekturprüfung** und **start**. Der Prozess ruft diese Befehle in der Phase `verify` auf.

## 8. Optionen
Welche Schlüssel das Binding unter `stack.<rolle>.options` in `fabric.yaml` versteht (z. B. Versionen, Basispaket, Persistenz) und ihre Standardwerte.

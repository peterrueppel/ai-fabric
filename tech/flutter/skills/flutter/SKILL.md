---
name: flutter
description: Technik-Binding "flutter" (Rolle frontend). Setzt Driving Ports mit menschlichem Akteur und Read Models als Flutter-App für Android und iOS nach Ports & Adapters um, nutzt den OpenAPI-Vertrag, hält bei Bedarf einen lokalen Bestand mit Abgleich und prüft Schichten mit einem Architekturtest. Nutzen, wenn fabric.yaml stack.frontend.binding = flutter ist und App-Code angelegt, geändert, getestet oder geprüft wird.
---

# Binding flutter (Rolle: frontend)

Erfüllt den Vertrag `tech-binding-contract.md` aus dem Skill `fabric-method:domain-model`. Platzhalter: `{ctx}` = Kontext kleingeschrieben, `{Port}` / `{port}` = Name des Driving Ports in PascalCase / snake_case, `{op}` = Operation in kebab-case, `{seite}` = snake_case des Seitennamens aus `konzeption/ux/{ctx}/ux.md`, `{paket}` = `name` aus `pubspec.yaml`.

Grundhaltung: Die App ist ein **Driving Adapter** des Backends. Fachregeln (Invarianten) setzt das Backend durch. Die App darf sie nur zur Benutzerführung vorab prüfen und muss mit dem 409-Fehler trotzdem umgehen können. Innen gilt Ports & Adapters: UI → Anwendung → Port ← Adapter.

## 1. Typ-Mapping

| Modell | DTO (Leitung, generiert) | App-Domäne |
|---|---|---|
| string, text | `String` | `String` |
| integer | `int` | `int` |
| decimal | `String` | `Decimal` (Paket `decimal`), nie `double` |
| boolean | `bool` | `bool` |
| date | `String` | `DateTime.utc(jahr, monat, tag)`, Anzeige über eine Formatierfunktion in `domain` |
| time | `String` | `String` (ISO), Anzeige über eine Formatierfunktion in `domain` |
| datetime | `String` | `DateTime` in UTC (im Adapter umgewandelt), Anzeige in Ortszeit |
| duration | `String` | `Duration` (im Adapter aus ISO-8601 umgewandelt) |
| uuid, Identity | `String` | `extension type const {Agg}Id(String wert)` |
| list<X> | `List<X>` | `List<X>`, unveränderlich (`List.unmodifiable`) |
| Enum | `enum` mit Leitungswert | `enum` |
| Value Object, Read Model | generierte Klasse | `final class` mit `final`-Feldern, `const`-Konstruktor, `==` und `hashCode` |
| `required: false` | nullbares Feld | `T?` |

## 2. Struktur-Mapping

```
lib/
├── main.dart / app.dart                   # Start, Router, nutzt nur die Module der Kontexte
├── shared/                                # UI-Bausteine, Problem-Details-Behandlung, nichts Fachliches
└── {ctx}/
    ├── {ctx}_modul.dart                   # Verdrahtung: erzeugt Adapter und Controller, liefert die Routen des Kontexts
    ├── domain/                            # Typen (Read Models, VOs, Enums, Ids), reine Funktionen; KEIN Flutter
    ├── application/
    │   ├── {port}_port.dart               # abstract interface class {Port}Port, eine Methode je Operation (Future)
    │   ├── {port}_controller.dart         # ChangeNotifier: Zustand der Seite, ruft den Port, übersetzt Fehler
    │   ├── {port}_bestand.dart            # nur mit lokalem Bestand: Driven Port für Bestand und Warteschlange
    │   └── {port}_abgleich.dart           # nur mit lokalem Bestand: Anwendungsfall Abgleich
    ├── adapter/
    │   ├── http/
    │   │   ├── api/                       # aus umsetzung/contracts/openapi/{ctx}.yaml generiert, nie von Hand ändern
    │   │   └── {port}_http_adapter.dart   # implements {Port}Port, DTO ↔ Domäne
    │   └── local/                         # nur mit lokalem Bestand
    │       └── {port}_drift_bestand.dart  # implements {Port}Bestand (SQLite über drift)
    └── ui/
        ├── {seite}_page.dart              # eine Seite je Eintrag unter „Seiten“ in konzeption/ux/{ctx}/ux.md
        └── widgets/                       # darstellende Widgets ohne Controller, z. B. {op}_form.dart
```

| Modell | Konstrukt |
|---|---|
| Driving Port (Akteur ≠ system) | `{Port}Port` (Port) + `{Port}Controller` (Anwendung) |
| Command | Controller-Methode `{command}()`, Formular für die `params`, die laut UX-Spezifikation eingegeben werden, auf der dort genannten Seite |
| Query / Read Model | Controller-Methode `lade{Query}()`, Ergebnis als Feld des Controller-Zustands |
| `failsWith` | Controller bildet Problem-Details-`type` auf eine Fehlerart ab; Texte aus der UX-Spezifikation in `ui/fehlertexte.dart` |
| Invariante | optional als reine Prüffunktion in `domain` (Benutzerführung), Name nennt die ID |

Konventionen: Zustand über `ChangeNotifier` und `ListenableBuilder`, Abhängigkeiten über Konstruktoren (kein Service-Locator), Routen mit `go_router`, Zustand der Seite als `sealed class` je Zustand der UX-Spezifikation. Fachbegriffe aus dem Modell 1:1 in Namen und Texten verwenden.

### Lokaler Bestand (nur wenn `ux.md` Operationen ohne Verbindung verlangt)

- `{Port}Bestand` (Driven Port in `application`) hält die Read Models der betroffenen Queries und die Warteschlange noch nicht übertragener Commands. Jeder Eintrag der Warteschlange trägt eine in der App erzeugte Kennung, damit eine wiederholte Übertragung nichts doppelt ausführt.
- Der Controller liest **immer** aus dem Bestand und legt Commands in die Warteschlange. Er kennt den Zustand der Verbindung nicht.
- `{Port}Abgleich` (Anwendungsfall) überträgt die Warteschlange in der Reihenfolge der Eingabe über den `{Port}Port` und holt danach die Read Models neu. Er läuft beim Start der App, wenn eine Verbindung entsteht, und auf Wunsch des Akteurs.
- Lehnt das Backend einen Command beim Abgleich ab, bleibt er mit seinem `failsWith`-Fehler im Bestand, bis die Oberfläche ihn wie in der UX-Spezifikation gezeigt hat. Bricht die Verbindung ab, bleibt der Rest der Warteschlange unverändert.
- Der Bestand ist ein Zwischenspeicher für Angaben des Backends. **Angaben, die das Gerät nie verlassen sollen, deckt er nicht ab:** Einen Kontext ohne Backend, der ganz auf dem Gerät lebt, bietet dieses Binding nicht an. Verlangt ein Projekt das, als Lücke melden und per ADR des Projekts regeln.

## 3. Abhängigkeitsregel und ihre Durchsetzung

Vorlage `templates/architecture_test.dart` nach `test/architecture_test.dart` kopieren und `{paket}` ersetzen. Der Test liest alle `import`- und `export`-Anweisungen unter `lib/`. Regeln:
- `domain` → nur eigene `domain` und `shared`; kein Flutter, kein `dart:io`, kein `dart:ui`, Fremdpakete nur aus der Liste `fachlichErlaubtePakete`
- `application` → eigene `domain` und `application`, `shared`; aus Flutter nur `foundation.dart`
- `adapter` → eigene `domain`, `application` und `adapter`, `shared`
- `ui` → eigene `domain`, `application` und `ui`, `shared` (**nie** `adapter`, keine Pakete für Leitung und Speicher)
- `{ctx}_modul.dart` → alle Schichten des eigenen Kontexts; `main.dart` und `app.dart` → nur die Module und `shared`
- kein Kontext importiert aus einem anderen Kontext

Verstöße lassen den Test scheitern. Die Listen in der Vorlage nur per ADR erweitern, die Regeln nicht lockern.

## 4. Schnitt der Oberfläche
Ein Ordner und ein Routenbereich je Bounded Context (`/{ctx}/...`), geliefert von `{ctx}_modul.dart`. Kontextübergreifende Navigation nur über Routen, nie über Imports. Innerhalb des Kontexts bestimmt die UX-Spezifikation (Skill `fabric-method:ux-design`) Seiten und Navigation. Eine Seite darf mehrere Controller ihres Kontexts nutzen. Der HTML-Entwurf unter `konzeption/ux/{ctx}/` ist keine Codevorlage, umgesetzt wird mit den Bausteinen aus `options.ui` und `shared/`.

## 5. API-Vertrag
- DTOs und Client werden mit `swagger_parser` aus `../contracts/openapi/{ctx}.yaml` nach `lib/{ctx}/adapter/http/api/` generiert (Pfad relativ zu `stack.frontend.path` anpassen), je Kontext ein Eintrag in `swagger_parser.yaml`. Aufruf: `dart run swagger_parser`, danach `dart run build_runner build --delete-conflicting-outputs`. Nach jeder Vertragsänderung neu generieren. Die Schlüssel der Konfiguration gegen die Dokumentation der eingesetzten Version prüfen.
- Der HTTP-Adapter nutzt **nur** Pfade aus dem Vertrag. Die Adresse des Backends kommt aus `--dart-define=BACKEND_URL=...` (Standard `options.backendUrl`), dahinter `options.apiBaseUrl`.
- `shared/problem_details.dart`: liest `application/problem+json`, liefert `type`, `title`, `detail`.
- Läuft das Backend ohne TLS (Entwicklung, lokales Netz), braucht Android eine `network_security_config.xml`, die Klartext nur für diese Adresse erlaubt, und iOS eine Ausnahme in `Info.plist`. Nie Klartext für alle Adressen freigeben. Der Android-Emulator erreicht den Entwicklungsrechner unter `10.0.2.2`.

## 6. Tests

| Ebene | Inhalt |
|---|---|
| domain | reine Funktionen, `test()` ohne Widgets |
| application | Controller mit Fake-Port: Zustände, Fehlerabbildung je `failsWith`. Mit lokalem Bestand: Abgleich mit Fake-Port und Fake-Bestand (übertragen, abgelehnt, Verbindung bricht ab, wiederholte Übertragung) |
| adapter/http | `Dio` mit einem Test-`HttpClientAdapter`: Pfad, Methode und Body laut Vertrag, DTO-Mapping |
| adapter/local | Bestand gegen eine SQLite-Datenbank im Speicher |
| ui | `testWidgets` je Seite mit Fake-Port: Formular, Anzeige des Read Models, Fehlermeldung bei 409, alle Zustände der UX-Spezifikation |
| Architektur | `test/architecture_test.dart` |

Testnamen in der Fachsprache. Fakes der Ports liegen unter `test/{ctx}/fakes/` und werden von allen Ebenen geteilt.

### Akzeptanztests als Widget-Tests

Dieses Binding führt die Feature-Dateien selbst aus, **an der Oberfläche mit Fake-Ports**, als Teil des Befehls **test**. Ob das Backend die Regel wirklich durchsetzt, prüfen dessen Akzeptanztests. Gegen das Gesamtsystem laufen sie hier nicht.

Vorlagen `templates/gherkin.dart` und `templates/acceptance_test.dart` nach `test/acceptance/` kopieren.

- **Auswahl:** `stories` in `acceptance_test.dart` nennt je umgesetzter Operation `'{ctx}/{op}'`. Jeder Slice ergänzt seinen Eintrag. Die Feature-Dateien bleiben unter `konzeption/stories/` und werden weder kopiert noch geändert. Undefinierte und mehrdeutige Schritte, eine Story ohne Szenarien und eine leere Auswahl lassen den Lauf scheitern.
- **Schrittdefinitionen:** `test/acceptance/{ctx}/{thema}_schritte.dart` mit einer Funktion `registriere{Thema}Schritte(Schritte<Welt> s)`. Platzhalter `{string}`, `{int}`, `{float}`; die Werte kommen als Text an.
- **Zustand:** `test/acceptance/welt.dart` mit der Klasse `Welt(WidgetTester tester)`: startet die App mit den Fake-Ports aller Kontexte, je Szenario neu.
- **Ausgangslage** (`Angenommen`) in den Fakes herstellen. `Wenn` bedient die Oberfläche, `Dann` prüft, was der Akteur sieht.
- **Elemente finden:** nur über sichtbaren Text, Beschriftung und Semantik (`find.text`, `find.bySemanticsLabel`, `find.widgetWithText`), keine Schlüssel. Lässt sich ein Element so nicht finden, ist das eine Lücke der Oberfläche: beheben.
- **Fehler:** `Dann ... "X" abgelehnt` prüft den Text, den die UX-Spezifikation für `X` vorgibt. Der Fake-Port liefert dafür den Fehler `X`.
- **Operation mit `actor: system`:** hat keine Oberfläche, ihre Story wird nicht eingetragen.
- **Grenzen der Vorlage:** Datentabellen und Doc Strings an Schritten werden beim Laden abgelehnt. Braucht eine Story sie, die Vorlage erweitern, nicht die Feature-Datei ändern.

## 7. Projektgerüst und Befehle

Gerüst unter `stack.frontend.path`:
- `flutter create --platforms={options.platforms} --org {options.org} --project-name {paket} .`
- `flutter pub add dio go_router decimal json_annotation retrofit`, `flutter pub add --dev swagger_parser build_runner json_serializable retrofit_generator`; mit lokalem Bestand zusätzlich `flutter pub add drift drift_flutter` und `flutter pub add --dev drift_dev`
- Vorlagen aus 3. und 6. kopieren, `shared/` und `swagger_parser.yaml` anlegen, Klartext-Ausnahme laut 5. eintragen
- `analysis_options.yaml` mit `flutter_lints`, Warnungen als Fehler

| Befehl | Aufruf (im `path`) |
|---|---|
| build | `flutter build apk --debug` (bei `platforms` mit `ios` auf einem Mac zusätzlich `flutter build ios --debug --no-codesign`) |
| test | `flutter test` (enthält Akzeptanztests und Architekturtest) |
| akzeptanztest | `flutter test test/acceptance` |
| architekturprüfung | `flutter analyze && flutter test test/architecture_test.dart` |
| start | `flutter run --dart-define=BACKEND_URL={options.backendUrl}` |
| start für Systemtests | `flutter run -d {gerät} --dart-define=BACKEND_URL={adresse}` |

Die App wird auf einem Gerät oder Emulator gestartet und hat keinen eigenen Port. `{adresse}` ist das Backend auf seinem Systemtest-Port, aus Sicht des Geräts.

## 8. Optionen (`stack.frontend.options`)

| Schlüssel | Standard | Bedeutung |
|---|---|---|
| `org` | **Pflicht** | Kennung des Herausgebers in umgekehrter Domain-Schreibweise |
| `platforms` | `android` | `android`, `ios` oder `android,ios` |
| `flutter` | aktuelle stabile Version | Version des SDK |
| `ui` | `material` | `material` oder `cupertino` |
| `apiBaseUrl` | `/api` | Präfix für alle API-Aufrufe |
| `backendUrl` | `http://10.0.2.2:8080` | Adresse des Backends in der Entwicklung |
| `locale` | `de` | Sprache für Formate und Texte |

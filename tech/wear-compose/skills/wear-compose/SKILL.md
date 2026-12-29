---
name: wear-compose
description: Technik-Binding "wear-compose" (Rolle frontend). Setzt Driving Ports mit menschlichem Akteur und Read Models als eigenständige Uhren-App für Wear OS in Kotlin mit Compose for Wear OS nach Ports & Adapters um, nutzt den OpenAPI-Vertrag direkt per HTTP oder trägt in einem Kontext ohne Backend die Fachregeln selbst, hält bei Bedarf einen lokalen Bestand mit Abgleich und prüft Schichten mit einem Architekturtest. Nutzen, wenn ein Stack-Eintrag der Rolle frontend in fabric.yaml das Binding wear-compose hat und Code der Uhren-App angelegt, geändert, getestet oder geprüft wird.
---

# Binding wear-compose (Rolle: frontend)

Erfüllt den Vertrag `tech-binding-contract.md` aus dem Skill `fabric-method:domain-model`. Platzhalter: `{ctx}` = Kontext kleingeschrieben, `{Ctx}` = Kontext in PascalCase, `{Port}` = Name des Driving Ports, `{op}` = Operation in kebab-case, `{Seite}` = PascalCase des Seitennamens aus der `ux.md` dieser Oberfläche, `{basePackage}` = `options.basePackage`, `{eintrag}` = Stack-Eintrag, unter dem das Binding in `fabric.yaml` steht (`frontend` oder `frontend-<name>`).

Grundhaltung: Die App ist ein **Driving Adapter** des Backends. Fachregeln (Invarianten) setzt das Backend durch. Die App darf sie nur zur Benutzerführung vorab prüfen und muss mit dem 409-Fehler trotzdem umgehen können. Innen gilt Ports & Adapters: UI → Anwendung → Port ← Adapter. Ausnahme ist ein **Kontext ohne Backend**, siehe Abschnitt 2.

Die App läuft **eigenständig** auf der Uhr: Sie ruft das Backend, falls es eines gibt, selbst auf und braucht keine Begleit-App auf dem Handy. Eine Uhr zeigt wenig und wird nur Sekunden bedient. Welche Operationen sie anbietet, legt die `ux.md` dieser Oberfläche fest, nicht das Binding.

## 1. Typ-Mapping

| Modell | DTO (Leitung, generiert) | App-Domäne |
|---|---|---|
| string, text | `String` | `String` |
| integer | `Long` | `Long` |
| decimal | `String` | `java.math.BigDecimal`, nie `Double` |
| boolean | `Boolean` | `Boolean` |
| date | `String` | `java.time.LocalDate`, Anzeige über eine Formatierfunktion in `domain` |
| time | `String` | `java.time.LocalTime` |
| datetime | `String` | `java.time.Instant` (im Adapter umgewandelt), Anzeige in Ortszeit |
| duration | `String` | `java.time.Duration` (im Adapter aus ISO-8601 umgewandelt) |
| uuid, Identity | `String` | `@JvmInline value class {Agg}Id(val wert: String)` |
| list<X> | `List<X>` | `List<X>` (nur lesend) |
| Enum | `enum class` mit Leitungswert `value` | `enum class` |
| Value Object, Read Model | generierte `data class` | `data class` mit `val`-Feldern |
| `required: false` | nullbares Feld | `T?` |

## 2. Struktur-Mapping

```
app/src/main/kotlin/{basePackage als Pfad}/
├── MainActivity.kt / App.kt               # Start, Navigation, nutzt nur die Module der Kontexte
├── shared/                                # Http.kt, ProblemDetails.kt, Fehler.kt, UI-Bausteine; nichts Fachliches
└── {ctx}/
    ├── {Ctx}Modul.kt                      # Verdrahtung: erzeugt Adapter und ViewModels, liefert die Routen des Kontexts
    ├── domain/                            # Typen (Read Models, VOs, Enums, Ids), reine Funktionen; KEIN Android
    ├── application/
    │   ├── {Port}Port.kt                  # interface {Port}Port, eine suspend-Methode je Operation
    │   ├── {Port}ViewModel.kt             # ViewModel: Zustand der Seite als StateFlow, ruft den Port, übersetzt Fehler
    │   ├── {Port}Bestand.kt               # nur mit lokalem Bestand: Driven Port für Bestand und Warteschlange
    │   └── {Port}Abgleich.kt              # nur mit lokalem Bestand: Anwendungsfall Abgleich
    ├── adapter/
    │   ├── http/{Port}HttpAdapter.kt      # implementiert {Port}Port, DTO ↔ Domäne
    │   └── local/{Port}RoomBestand.kt     # nur mit lokalem Bestand: implementiert {Port}Bestand
    └── ui/
        ├── {Seite}Page.kt                 # eine Seite je Eintrag unter „Seiten“ in der ux.md dieser Oberfläche
        ├── Fehlertexte.kt                 # Texte der UX-Spezifikation je Fehlerart
        └── bausteine/                     # darstellende Composables ohne ViewModel
app/build/generated/openapi/{ctx}/         # Paket {basePackage}.{ctx}.adapter.http.api, aus dem Vertrag erzeugt, nicht versioniert
```

| Modell | Konstrukt |
|---|---|
| Driving Port (Akteur ≠ system) | `{Port}Port` (Port) + `{Port}ViewModel` (Anwendung) |
| Command | Methode `{command}()` des ViewModels; Eingaben für die `params`, die laut UX-Spezifikation eingegeben werden, auf der dort genannten Seite |
| Query / Read Model | Methode `lade{Query}()` des ViewModels, Ergebnis im Zustand |
| `failsWith` | `enum class {Port}Fehler(val type: String)` in `application`, das ViewModel bildet den Problem-Details-`type` darauf ab; Texte in `ui/Fehlertexte.kt` |
| Invariante | optional als reine Prüffunktion in `domain` (Benutzerführung), Name nennt die ID |

Konventionen:
- Zustand der Seite als `sealed interface` mit einem Fall je Zustand der UX-Spezifikation, veröffentlicht als `StateFlow`. Die Seite liest ihn mit `collectAsStateWithLifecycle()`.
- Abhängigkeiten über Konstruktoren, kein Injektions-Framework. `{Ctx}Modul` hat einen Konstruktor mit den Ports (für Tests) und einen mit dem HTTP-Client (für den Betrieb). ViewModels entstehen im Modul über `viewModel { ... }`, nie in einer Seite.
- Der Adapter wirft `Abgelehnt(type)` bei 409 und `TechnischerFehler` bei allem anderen (Vorlage `templates/shared/`).
- Oberfläche mit `androidx.wear.compose.material3`: `AppScaffold` um die Navigation, `ScreenScaffold` je Seite, Listen als `ScalingLazyColumn`, damit sie der runden Anzeige folgen und sich mit der Krone bewegen lassen. Navigation mit `SwipeDismissableNavHost`, Zurück ist die Wischgeste.
- Fachbegriffe aus dem Modell 1:1 in Namen und Texten verwenden.
- **Kachel und Komplikation** (Anzeige außerhalb der App) gibt es nur, wenn `ux.md` sie als Seite nennt. Sie liegen unter `ui/`, lesen über einen Port aus dem lokalen Bestand und rufen das Backend nie selbst auf. Die Vorlagen enthalten dafür nichts: Bibliotheken und Aufbau gegen die Dokumentation der eingesetzten Version prüfen.

### Lokaler Bestand (nur wenn `ux.md` Operationen ohne Verbindung verlangt)

- `{Port}Bestand` (Driven Port in `application`) hält die Read Models der betroffenen Queries und die Warteschlange noch nicht übertragener Commands. Jeder Eintrag der Warteschlange trägt eine in der App erzeugte Kennung, damit eine wiederholte Übertragung nichts doppelt ausführt.
- Das ViewModel liest **immer** aus dem Bestand und legt Commands in die Warteschlange. Es kennt den Zustand der Verbindung nicht.
- `{Port}Abgleich` (Anwendungsfall) überträgt die Warteschlange in der Reihenfolge der Eingabe über den `{Port}Port` und holt danach die Read Models neu. Er läuft beim Start der App, wenn eine Verbindung entsteht, und auf Wunsch des Akteurs. Den Anstoß im Hintergrund gibt ein Adapter (`androidx.work` mit der Bedingung „Netz vorhanden“).
- Lehnt das Backend einen Command beim Abgleich ab, bleibt er mit seinem `failsWith`-Fehler im Bestand, bis die Oberfläche ihn wie in der UX-Spezifikation gezeigt hat. Bricht die Verbindung ab, bleibt der Rest der Warteschlange unverändert.
- Umsetzung des Bestands mit `androidx.room`. Die Bibliotheken dafür stehen **nicht** im Katalog der Vorlage und sind dort nicht erprobt: beim ersten Slice mit Bestand eintragen und im Bericht nennen.
- Der Bestand ist ein Zwischenspeicher für Angaben des Backends. **Angaben, die das Gerät nie verlassen sollen, deckt er nicht ab.** Dafür gibt es den Kontext ohne Backend.

### Kontext ohne Backend

Lebt ein Kontext ganz auf der Uhr, hat sein API-Vertrag keine Pfade (`paths: {}`), und ein ADR des Projekts begründet das. Dann ist die App für diesen Kontext nicht Driving Adapter eines Backends, sondern trägt Domäne und Anwendungsfälle selbst. Hat der Vertrag keine Pfade, aber es fehlt das ADR, als Lücke melden.

| Modell | Ort | Konstrukt |
|---|---|---|
| Aggregat, Entity | `domain/{Agg}.kt` | Klasse mit Verhalten, Zustand nur über Methoden änderbar, je Command eine Methode |
| Value Object | `domain/` | `data class`, prüft ihre `rules` in `init` |
| Invariante | `domain/` | in der Methode, die sie laut `checks` prüft, Kommentar mit der ID |
| `failsWith` | `domain/` | `Abgelehnt("<Fehler>")` aus `shared`; das ViewModel bildet ihn ab wie eine Ablehnung des Backends |
| Domain Service | `domain/{Service}.kt` | reine Funktion oder zustandslose Klasse |
| Event | `domain/` | `data class`, Rückgabe der Methode des Aggregats. Hat es keinen Empfänger, endet es im Dienst |
| Read Model | `domain/` | `data class` |
| Driving Port (Akteur ≠ system) | `application/{Port}Port.kt` | Schnittstelle wie sonst |
| Anwendungsfälle | `application/{Port}Dienst.kt` | implementiert `{Port}Port`, lädt, ruft das Aggregat, speichert. Schreibende Aufrufe laufen nacheinander (`Mutex`) |
| Driven Port | `application/{Name}.kt` | Schnittstelle mit dem Namen aus dem Modell |
| Driven Adapter | `adapter/local/` | implementiert den Driven Port |

- Der Driving Port gibt nur Read Models heraus, nie ein Aggregat. Ein veränderliches Objekt im `StateFlow` gilt nach einer Änderung als gleich, und die Seite bliebe stehen.
- `{Ctx}Modul` erzeugt den Dienst mit den Adaptern. Für Tests nimmt es stattdessen die Driven Ports entgegen.
- **Mitgelieferte Inhalte** liegen als JSON unter `app/src/main/assets/{ctx}/` und werden mit `kotlinx.serialization` gelesen. Schon ein Test prüft die Datei gegen die Regeln des Modells, nicht erst die laufende App.
- **Zustand** liegt als JSON im privaten Verzeichnis der App: in eine zweite Datei schreiben, dann umbenennen. Der gespeicherte Stand trägt eine Versionsnummer. Was bei fehlendem oder unlesbarem Stand gilt, sagt das Modell. Für große oder oft geänderte Bestände stattdessen `androidx.room`, wie beim lokalen Bestand.
- Dateizugriff läuft im Adapter auf `Dispatchers.IO`.
- `adapter/http/`, `{Port}Bestand` und `{Port}Abgleich` gibt es hier nicht.

## 3. Abhängigkeitsregel und ihre Durchsetzung

Vorlage `templates/ArchitekturTest.kt` nach `app/src/test/kotlin/{basePackage als Pfad}/ArchitekturTest.kt` kopieren und `{basePackage}` ersetzen. Der Test liest Paket und Importe aller Dateien unter `app/src/main/kotlin`. Regeln:
- `domain` → nur eigene `domain` und `shared`; fremde Pakete nur `kotlin.`, `java.time.`, `java.math.`, `java.util.`
- `application` → eigene `domain` und `application`, `shared`; zusätzlich `kotlinx.coroutines.`, `androidx.lifecycle.ViewModel` und `viewModelScope`
- `adapter` → eigene `domain`, `application` und `adapter`, `shared`
- `ui` → eigene `domain`, `application` und `ui`, `shared` (**nie** `adapter`, keine Pakete für Leitung und Speicher)
- `{Ctx}Modul.kt` → alle Schichten des eigenen Kontexts; `MainActivity.kt` und `App.kt` → nur die Module und `shared`
- kein Kontext importiert aus einem anderen Kontext
- keine voll qualifizierten Namen aus `{basePackage}` im Code, weil sie die Prüfung der Importe umgehen

Verstöße lassen den Test scheitern. Die Listen in der Vorlage nur per ADR erweitern, die Regeln nicht lockern. Dazu kommt `lintDebug` mit Warnungen als Fehlern, ebenso der Übersetzer (`allWarningsAsErrors`).

## 4. Schnitt der Oberfläche
Ein Paket und ein Routenbereich je Bounded Context (`{ctx}/...`), geliefert von `{Ctx}Modul.kt`. Kontextübergreifende Navigation nur über Routen, nie über Importe. Innerhalb des Kontexts bestimmt die UX-Spezifikation (Skill `fabric-method:ux-design`) Seiten und Navigation. Eine Seite darf mehrere ViewModels ihres Kontexts nutzen. Der HTML-Entwurf ist keine Codevorlage, umgesetzt wird mit den Bausteinen aus `androidx.wear.compose` und `shared/`.

## 5. API-Vertrag
- DTOs und Schnittstellen erzeugt der Build mit dem OpenAPI Generator (`kotlin`, `jvm-retrofit2`, `kotlinx_serialization`) aus `umsetzung/contracts/openapi/{ctx}.yaml` in das Paket `{basePackage}.{ctx}.adapter.http.api`. Je Kontext ein Eintrag in der Liste `kontexte` in `app/build.gradle.kts`. Der Code entsteht bei jedem Build neu und wird nicht versioniert. Die Einstellungen der Vorlage bilden `uuid`, `decimal` und alle Datumsformate auf `String` ab, die Umwandlung leistet der Adapter.
- Der HTTP-Adapter nutzt **nur** die erzeugten Schnittstellen. Die Adresse des Backends kommt aus `-PbackendUrl=...` (Standard `options.backendUrl`) und steht als `BuildConfig.BACKEND_URL` bereit. Die Pfade des Vertrags enthalten ihr Präfix schon.
- Ein Kontext ohne Backend hat im Vertrag keine Pfade: Er kommt nicht in die Liste `kontexte`, und es entsteht kein HTTP-Adapter.
- `shared/ProblemDetails.kt` liest `application/problem+json`, `shared/Http.kt` baut den Client und übersetzt Fehlerantworten.
- Läuft das Backend ohne TLS (Entwicklung, lokales Netz), erlaubt `res/xml/network_security_config.xml` Klartext nur für diese Adresse. Nie Klartext für alle Adressen freigeben. Der Emulator erreicht den Entwicklungsrechner unter `10.0.2.2`.
- Eine Uhr hat ihr Netz über WLAN oder über das gekoppelte Handy. Ob ein Backend im lokalen Netz auf beiden Wegen erreichbar ist, am Gerät prüfen und das Ergebnis im Bericht nennen.

## 6. Tests

Alle Tests laufen auf dem Entwicklungsrechner ohne Gerät und ohne Emulator. Tests der Oberfläche nutzen Robolectric mit der Anzeige einer kleinen runden Uhr (`app/src/test/resources/robolectric.properties`).

| Ebene | Inhalt |
|---|---|
| domain | reine Funktionen, einfache Tests |
| application | ViewModel mit Fake-Port: Zustände, Fehlerabbildung je `failsWith`. Mit lokalem Bestand: Abgleich mit Fake-Port und Fake-Bestand (übertragen, abgelehnt, Verbindung bricht ab, wiederholte Übertragung) |
| adapter/http | gegen `MockWebServer`: Pfad, Methode und Body laut Vertrag, DTO-Mapping, 409 wird `Abgelehnt` mit dem `type` |
| adapter/local | Bestand gegen eine Datenbank im Speicher |
| ui | je Seite mit Fake-Port und `createComposeRule()` (aus `androidx.compose.ui.test.junit4.v2`): Anzeige des Read Models, Eingaben, Fehlermeldung bei 409, alle Zustände der UX-Spezifikation |
| Architektur | `ArchitekturTest.kt` |

In einem **Kontext ohne Backend** kommen hinzu: `domain` mit mindestens einem Test je Invariante und je `failsWith`-Fehler, der die ID nennt; `application` mit dem Dienst und Fake-Driven-Ports; `adapter/local` gegen echte Dateien in einem Testverzeichnis (speichern, neu laden, fehlend, unlesbar) und gegen die mitgelieferten Inhalte. `adapter/http` entfällt.

Testnamen in der Fachsprache (Namen in Backticks). Fakes der Ports liegen unter `app/src/test/kotlin/{basePackage als Pfad}/{ctx}/fakes/` und werden von allen Ebenen geteilt. In Tests der Anwendung `Dispatchers.setMain(UnconfinedTestDispatcher())` setzen. ViewModels vor `setContent` erzeugen, nicht darin.

### Akzeptanztests an der Oberfläche

Dieses Binding führt die Feature-Dateien selbst aus, **an der Oberfläche mit Fake-Ports**, als Teil des Befehls **test**. Ob das Backend die Regel wirklich durchsetzt, prüfen dessen Akzeptanztests. Gegen das Gesamtsystem laufen sie hier nicht.

In einem **Kontext ohne Backend** laufen sie mit dem **echten Dienst** und Fake-Driven-Ports. Sie prüfen dann auch die Fachregeln, denn kein Backend tut es.

Vorlagen `templates/Gherkin.kt` und `templates/AkzeptanzTest.kt` nach `app/src/test/kotlin/{basePackage als Pfad}/acceptance/` kopieren.

- **Auswahl:** `stories` in `AkzeptanzTest.kt` nennt je Operation, die **diese Oberfläche** umsetzt, `"{ctx}/{op}"`. Jeder Slice ergänzt seinen Eintrag. Die Feature-Dateien bleiben unter `konzeption/stories/` und werden weder kopiert noch geändert. Der Lauf findet sie über das nächste Verzeichnis aufwärts mit `fabric.yaml`. Undefinierte und mehrdeutige Schritte, eine Story ohne Szenarien und eine leere Auswahl lassen `AkzeptanzAuswahlTest` scheitern.
- **Schrittdefinitionen:** `acceptance/{ctx}/{Thema}Schritte.kt` mit einer Funktion `registriere{Thema}Schritte(s: Schritte<Welt>)`, eingetragen in `alleSchritte()`. Platzhalter `{string}`, `{int}`, `{float}`; die Werte kommen als Text an.
- **Zustand:** `acceptance/Welt.kt` mit der Klasse `Welt(compose: ComposeContentTestRule)`: hält die Fake-Ports aller Kontexte und startet die App mit ihnen beim ersten Zugriff auf die Oberfläche, also nach der Ausgangslage. Je Szenario neu.
- **Ausgangslage** (`Angenommen`) in den Fakes herstellen. `Wenn` bedient die Oberfläche, `Dann` prüft, was der Akteur sieht.
- **Elemente finden:** nur über sichtbaren Text und Beschriftung (`onNodeWithText`, `onNodeWithContentDescription`), keine Test-Kennungen. Lässt sich ein Element so nicht finden, ist das eine Lücke der Oberfläche: beheben.
- **Fehler:** `Dann ... "X" abgelehnt` prüft den Text, den die UX-Spezifikation für `X` vorgibt. Der Fake-Port wirft dafür `Abgelehnt` mit dem `type` von `X`. In einem Kontext ohne Backend lehnt der echte Dienst ab. Lässt sich die Ablehnung über die Oberfläche nicht auslösen, ruft der Schritt den Port direkt auf.
- **Operation mit `actor: system`** und Operationen, die diese Oberfläche nicht anbietet: Ihre Story wird nicht eingetragen.
- **Datentabellen:** Die erste Zeile ist der Kopf. `schrittMitTabelle("...") { welt, werte, tabelle -> }` bekommt je Zeile eine Zuordnung von Spalte zu Zelle.
- **Grenzen der Vorlage:** Doc Strings an Schritten werden beim Laden abgelehnt. Braucht eine Story sie, die Vorlage erweitern, nicht die Feature-Datei ändern.

## 7. Projektgerüst und Befehle

Gerüst unter `stack.{eintrag}.path`:
- Inhalt von `templates/geruest/` kopieren und die Platzhalter ersetzen: `{projekt}`, `{basePackage}`, `{applicationId}`, `{appName}`, `{backendUrl}`, `{backendHost}` (Rechnername aus `backendUrl`), `{compileSdk}` und `{compileSdkMinor}` (aus `options.compileSdk`), `{targetSdk}`, `{minSdk}`, `{vertraege}` (Pfad von `path` zu `umsetzung/contracts/openapi`, in der Regel `../contracts/openapi`).
- **Mit Backend:** nur die Zeilen mit den Marken `<backend>` und `</backend>` löschen, ihren Inhalt behalten.
- **Ohne Backend** (`options.backendUrl: keine`, nur wenn kein Kontext der App ein Backend hat): alles zwischen den Marken samt Marken löschen, dazu im Manifest das Attribut `android:networkSecurityConfig`, die Datei `res/xml/network_security_config.xml` und aus `shared/` die Vorlagen `Http.kt` und `ProblemDetails.kt`. Die App hat dann keine Berechtigung für das Netz. Kommt später ein Kontext mit Backend hinzu, diese Teile aus dem Gerüst nachtragen.
- Gradle-Wrapper in der Version `options.gradle` anlegen. Das Android-SDK kommt aus `ANDROID_HOME` oder `local.properties` (nicht versionieren).
- Vorlagen aus 3. und 6. sowie `templates/shared/` kopieren, `MainActivity.kt` und `App.kt` anlegen.
- Das App-Symbol im Gerüst ist ein Platzhalter.

Die Versionen in `gradle/libs.versions.toml` sind der Stand, mit dem die Vorlagen zuletzt gebaut und getestet wurden. Sie dürfen angehoben werden, danach **build**, **test** und **architekturprüfung** ausführen.

| Befehl | Aufruf (im `path`) |
|---|---|
| build | `./gradlew assembleDebug` |
| test | `./gradlew testDebugUnitTest` (enthält Akzeptanztests und Architekturtest) |
| akzeptanztest | `./gradlew testDebugUnitTest --tests '*.acceptance.*'` |
| architekturprüfung | `./gradlew lintDebug testDebugUnitTest --tests '*ArchitekturTest'` |
| start | `./gradlew installDebug -PbackendUrl={options.backendUrl}`, danach `adb shell am start -n {applicationId}/{basePackage}.MainActivity`. Ohne Backend entfällt `-PbackendUrl` |
| start für Systemtests | wie start, mit `-PbackendUrl={adresse}` und dem Gerät in `ANDROID_SERIAL` |

Die App wird auf einer Uhr oder einem Emulator für Wear OS gestartet und hat keinen eigenen Port. `{adresse}` ist das Backend auf seinem Systemtest-Port, aus Sicht des Geräts.

## 8. Optionen (`stack.{eintrag}.options`)

| Schlüssel | Standard | Bedeutung |
|---|---|---|
| `basePackage` | **Pflicht** | Basispaket des Codes |
| `applicationId` | `basePackage` | Kennung der App auf dem Gerät. Soll sie später Daten mit einer Handy-App austauschen, müssen Kennung und Signatur beider Apps gleich sein |
| `appName` | `project.name` | Name der App auf der Uhr |
| `compileSdk` | `37.1` | API-Stand, gegen den gebaut wird (`<haupt>.<unter>`) |
| `targetSdk` | `36` | API-Stand, für den die App ausgelegt ist |
| `minSdk` | `30` | ältester unterstützter API-Stand (Wear OS 3) |
| `gradle` | `9.5.0` | Version des Gradle-Wrappers |
| `backendUrl` | `http://10.0.2.2:8080` | Adresse des Backends in der Entwicklung; `keine` für eine App ohne Backend |
| `locale` | `de` | Sprache für Formate und Texte |

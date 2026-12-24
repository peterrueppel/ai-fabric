---
name: java-spring
description: Technik-Binding "java-spring" (Rolle backend). Übersetzt das neutrale Domänenmodell und den API-Vertrag in Java mit Spring Boot nach Ports & Adapters, inklusive ArchUnit-Prüfung. Nutzen, wenn fabric.yaml stack.backend.binding = java-spring ist und Backend-Code angelegt, geändert, getestet oder geprüft wird.
---

# Binding java-spring (Rolle: backend)

Erfüllt den Vertrag `tech-binding-contract.md` aus dem Skill `fabric-method:domain-model`. Platzhalter: `{bp}` = `options.basePackage`, `{ctx}` = Kontextname kleingeschrieben, `{Agg}` = Aggregatname.

## 1. Typ-Mapping

| Modell | Java (required) | Java (`required: false`) |
|---|---|---|
| string, text | `String` | `String`, Getter liefert `Optional<String>` |
| integer | `long` | `Long` → `Optional<Long>` |
| decimal | `BigDecimal` | `BigDecimal` → `Optional` |
| boolean | `boolean` | `Boolean` → `Optional` |
| date / time | `LocalDate` / `LocalTime` | analog mit `Optional` |
| datetime | `Instant` | analog |
| duration | `Duration` | analog |
| uuid | `UUID` | analog |
| list<X> | `List<X>` (unveränderlich, `List.copyOf`) | leere Liste statt null |
| Enum | `enum` | |
| Value Object | `record` mit Validierung im kompakten Konstruktor | |
| Identity `XId` | `record XId(UUID value)` mit `static XId neu()` (bei `basedOn: string`/`integer` entsprechend) | |
| Read Model | `record` in `application.port.in` | |

## 2. Struktur-Mapping

```
{bp}/
├── {Projekt}Application.java                 # @SpringBootApplication
├── shared/domain/                            # AggregateRoot, DomainException, ValidationException (reines Java)
├── shared/application/                       # AggregatNichtGefunden
├── shared/adapter/web/ProblemDetailsAdvice   # Fehler → RFC 9457
└── {ctx}/
    ├── api/                                  # Published Language: Integration-Events als records, nur JDK-Typen
    ├── domain/model/                         # Aggregate, Entities, VOs, Ids, Enums, Domain Events, fachliche Fehler
    ├── domain/service/                       # Domain Services
    ├── application/port/in/                  # Driving Ports (Interfaces), Command-/Query-records, Read Models
    ├── application/port/out/                 # Driven Ports (Interfaces)
    ├── application/service/                  # Implementierung der Driving Ports
    ├── adapter/in/web/                       # @RestController je Driving Port, Request-/Response-DTOs
    ├── adapter/in/event/                     # Listener für konsumierte Integration-Events
    ├── adapter/out/persistence/              # JPA-Entities, Spring-Data-Repos, Mapper, Repository-Adapter
    └── adapter/out/messaging/                # Publisher-Adapter (Domain Event → api-Event)
```

| Modell | Konstrukt |
|---|---|
| Aggregate | Klasse `{Agg}` in `domain/model`, erbt `shared.domain.AggregateRoot`; **keine** JPA- oder Spring-Annotationen; Konstruktor privat, Erzeugung über statische Factory (= Command mit `creates: true`), Rekonstitution über `static {Agg} rekonstituieren(...)` |
| Entity | Klasse in `domain/model`, nur über die Wurzel erreichbar (package-private Mutatoren) |
| Invariante `INV-n` | private Methode `pruefe...()` in der Wurzel, Javadoc `INV-n: <Regel>`, wird von jedem Command aufgerufen, das sie unter `checks` hat |
| Command | öffentliche Methode der Wurzel in camelCase (`{command}(...)`), registriert Events über `registriere(event)` |
| Domain Event | `record` in `domain/model` |
| fachlicher Fehler | `class {Fehler} extends DomainException` in `domain/model`; `kontext()` = `{ctx}`, `code()` = kebab-case des Namens |
| Domain Service | Klasse in `domain/service`, reines Java |
| Driving Port | Interface `{Port}` in `application/port/in`, eine Methode je Operation; Parameter ist ein `record {Command}Command` bzw. `{Query}Query` |
| Anwendungsfall | `{Port}Service implements {Port}`, `@Service`, `@Transactional` an Commands; Ablauf nach Skill `ports-adapters` |
| Driven Port repository | Interface `{Agg}Repository` mit `Optional<{Agg}> finde({Agg}Id id)`, `void speichere({Agg} a)` plus zusätzliche Operationen |
| Driven Port gateway / publisher | Interface in `application/port/out`; publisher: `void veroeffentliche(List<Object> domainEvents)` |
| Driving Adapter web | `{Port}Controller`, Pfade **exakt** nach `umsetzung/contracts/openapi/{ctx}.yaml` |
| Driving Adapter event | `{Event}Listener` in `adapter/in/event`, übersetzt das api-Event (ACL laut `translation`) in ein Command |
| Driven Adapter persistence | `{Agg}JpaEntity`, `{Agg}JpaRepository extends JpaRepository`, `{Agg}PersistenceAdapter implements {Agg}Repository`, handgeschriebener Mapper |

Erlaubt in `application`: nur `org.springframework.stereotype` und `org.springframework.transaction.annotation`. Das ist ein bewusster Kompromiss zugunsten von Einfachheit.

## 3. Abhängigkeitsregel und ihre Durchsetzung

Vorlage `templates/ArchitectureTest.java` nach `src/test/java/{bp}/ArchitectureTest.java` kopieren und `${basePackage}` ersetzen. Abhängigkeit `com.tngtech.archunit:archunit-junit5` (test). Die Regeln:
- `domain` hängt nur von `java..` und `..domain..` ab
- `application` hängt nicht von `adapter` ab, Framework nur wie oben erlaubt
- `adapter.in` und `adapter.out` kennen sich nicht
- ein Kontext greift auf einen anderen nur über dessen `api`-Paket zu
- `api` hängt nur von JDK-Typen ab

Die Regeln dürfen nicht gelockert werden. Ausnahmen nur per ADR.

## 4. Integration zwischen Kontexten

Standard `architecture.style: modular-monolith`:
- Publisher-Adapter übersetzt Domain Events, die unter `integration.publishes` stehen, in `{ctx}.api.{Event}`-records und veröffentlicht sie über `ApplicationEventPublisher`.
- Konsument: `@TransactionalEventListener` (nach Commit) in `adapter/in/event`, ruft mit `@Transactional(propagation = REQUIRES_NEW)` den Driving Port mit `actor: system` auf.
- Bei `architecture.style: services`: ADR erstellen, Messaging-Adapter (z. B. Kafka) statt In-Process.

## 5. API-Vertrag

- Controller implementieren `umsetzung/contracts/openapi/{ctx}.yaml` exakt (Pfade, Methoden, Statuscodes). Kein Code-Generator; DTO-records heißen wie die Schemas.
- `ProblemDetailsAdvice` (`@RestControllerAdvice`) bildet ab: `DomainException` → 409 mit `type = urn:problem:{ctx}:{code}`; `ValidationException` und Bean-Validation-Fehler → 400 `urn:problem:validation`; `AggregatNichtGefunden` → 404. Nutzt `org.springframework.http.ProblemDetail`.
- Optional: `springdoc-openapi` nur zur Kontrolle, der Vertrag bleibt die Quelle.

## 6. Tests

| Ebene | Werkzeug | Inhalt |
|---|---|---|
| Domäne | JUnit 5 + AssertJ, **ohne Spring** | je Invariante und `failsWith` ein Test; `@DisplayName("INV-1: ...")` |
| Anwendungsfall | JUnit 5 mit In-Memory-Fakes der Driven Ports (Klassen im Testverzeichnis, kein Mockito für Repositories) | Ablauf, gespeicherter Zustand, gemeldete Events |
| Akzeptanz | Cucumber auf der JUnit Platform, **ohne Spring** | die Feature-Dateien der Stories, siehe unten |
| Persistenz | `@DataJpaTest` | Speichern und Laden ergibt ein gleiches Aggregat |
| Web | `@WebMvcTest` | Pfade, Statuscodes, Problem-Details-`type` laut Vertrag |
| Architektur | `ArchitectureTest` | siehe 3. |

Testmethoden in der Fachsprache: `{regelInFachsprache}()`, z. B. `doppelteZuordnungWirdAbgelehnt()`.

### Akzeptanztests mit Cucumber

Vorlage `templates/AcceptanceTest.java` nach `src/test/java/{bp}/AcceptanceTest.java` kopieren und die Platzhalter ersetzen.

- **Auswahl:** `@SelectDirectories` nennt je umgesetzter Operation das Story-Verzeichnis (`../../konzeption/stories/{ctx}/<operation>`, relativ zu `stack.backend.path`, bei tieferem Pfad anpassen). Jeder Slice ergänzt seines. Stories ohne umgesetzte Operation stehen nicht drin. Feature-Dateien werden weder kopiert noch geändert.
- **Schrittdefinitionen:** `src/test/java/{bp}/acceptance/{ctx}/{Aggregat oder Thema}Schritte.java`, Annotationen aus `io.cucumber.java.de` (`@Angenommen`, `@Wenn`, `@Dann`). Sie rufen nur Driving Ports auf und enthalten keine Fachlogik.
- **Zustand:** je Kontext eine Klasse `{Ctx}Welt` mit den Anwendungsfällen über In-Memory-Fakes der Driven Ports (dieselben wie in den Anwendungsfall-Tests) und dem letzten fachlichen Fehler. PicoContainer erzeugt sie je Szenario neu und reicht sie per Konstruktor an die Schrittklassen.
- **Ausgangslage** (`Angenommen`) über Driving Ports oder die Fakes herstellen. Zeit kommt aus einer festen `Clock`.
- **Eindeutigkeit:** Die Schritte aller Kontexte liegen im selben Glue-Paket. Gleichlautende Schritte dürfen nur einmal definiert sein. Meinen sie in zwei Kontexten Verschiedenes, ist das eine Lücke in den Stories: melden.
- **Fehler:** `Dann ... "X" abgelehnt` vergleicht `X` mit dem Namen der Fehlerklasse.

## 7. Projektgerüst und Befehle

Gerüst unter `stack.backend.path`, ohne Internetgenerator:
- `pom.xml` mit `spring-boot-starter-parent` (Version aus `options.springBoot`), Abhängigkeiten: `spring-boot-starter-web`, `spring-boot-starter-validation`, `spring-boot-starter-data-jpa`, Datenbanktreiber laut `options.database`, test: `spring-boot-starter-test`, `archunit-junit5`, `cucumber-java`, `cucumber-junit-platform-engine`, `cucumber-picocontainer` (Versionen über den Import von `io.cucumber:cucumber-bom` in `dependencyManagement`, Version aus `options.cucumber`), `junit-platform-suite`. Fehlen diese Abhängigkeiten in einem bestehenden Gerüst, ergänzen
- Maven Wrapper: `mvn -N wrapper:wrapper`
- `src/main/resources/application.yaml` mit Datenbank-Konfiguration
- `shared/domain/AggregateRoot` (Event-Sammlung: `registriere`, `entnehmeEvents`), `DomainException` (mit `kontext()`, `code()`), `ValidationException`; `shared/application/AggregatNichtGefunden`; `shared/adapter/web/ProblemDetailsAdvice`; `ArchitectureTest`

| Befehl | Aufruf (im `path`) |
|---|---|
| build | `./mvnw -q verify -DskipTests` |
| test | `./mvnw -q test` (enthält die Akzeptanztests) |
| akzeptanztest | `./mvnw -q test -Dtest=AcceptanceTest` |
| architekturprüfung | `./mvnw -q test -Dtest=ArchitectureTest` |
| start | `./mvnw spring-boot:run` |
| start für Systemtests | `./mvnw -q spring-boot:run -Dspring-boot.run.profiles=e2e -Dspring-boot.run.arguments=--server.port={port}` |

**Systemtest-Modus** (Profil `e2e`, nur anlegen, wenn `fabric.yaml` eine Rolle `systemtest` hat): Vorlage `templates/TestdatenController.java` nach `src/main/java/{bp}/shared/adapter/test/` kopieren. `POST /test/reset` leert die Datenbank; die Vorlage gilt für H2, bei `postgres` die Tabellen mit `TRUNCATE ... CASCADE` leeren. Braucht ein Szenario ein Datum, im selben Profil eine stellbare `Clock` mit `POST /test/uhr`. Diese Zugänge tragen immer `@Profile("e2e")`, das Profil wird nie produktiv aktiviert.

## 8. Optionen (`stack.backend.options`)

| Schlüssel | Standard | Bedeutung |
|---|---|---|
| `basePackage` | **Pflicht** | Wurzelpaket |
| `java` | `25` | Java-Version (`maven.compiler.release`) |
| `springBoot` | aktuelle stabile Version | Version des Parent-POM |
| `cucumber` | aktuelle stabile Version | Version von `cucumber-bom` |
| `database` | `h2` | `h2` (In-Memory, Entwicklung) oder `postgres` |
| `persistence` | `jpa` | derzeit nur `jpa` |

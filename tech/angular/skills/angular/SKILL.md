---
name: angular
description: Technik-Binding "angular" (Rolle frontend). Setzt Driving Ports mit menschlichem Akteur und Read Models als Angular-Oberfläche nach Ports & Adapters um, nutzt den OpenAPI-Vertrag und prüft Schichten mit eslint-plugin-boundaries. Nutzen, wenn fabric.yaml stack.frontend.binding = angular ist und Frontend-Code angelegt, geändert, getestet oder geprüft wird.
---

# Binding angular (Rolle: frontend)

Erfüllt den Vertrag `tech-binding-contract.md` aus dem Skill `fabric-method:domain-model`. Platzhalter: `{ctx}` = Kontext kleingeschrieben, `{Port}` = Name des Driving Ports, `{op}` = kebab-case der Operation, `{seite}` = kebab-case des Seitennamens aus `konzeption/ux/{ctx}/ux.md`.

Grundhaltung: Das Frontend ist ein **Driving Adapter** des Backends. Fachregeln (Invarianten) werden im Backend durchgesetzt. Das Frontend darf sie nur zur Benutzerführung vorab prüfen und muss mit dem 409-Fehler trotzdem umgehen können. Innen gilt trotzdem Ports & Adapters: UI → Anwendung → Port ← HTTP-Adapter.

## 1. Typ-Mapping

| Modell | DTO (Leitung, generiert) | Frontend-Domäne |
|---|---|---|
| string, text | `string` | `string` |
| integer | `number` | `number` |
| decimal | `string` | `string` (Rechnen nur mit Dezimal-Bibliothek, kein `number`) |
| boolean | `boolean` | `boolean` |
| date, time | `string` | `string` (ISO), Anzeige per `DatePipe` |
| datetime | `string` | `Date` (im Adapter umgewandelt) |
| duration | `string` | `string` (ISO-8601), Anzeige über eine Formatierfunktion in `domain` |
| uuid, Identity | `string` | Branded Type `type {Agg}Id = string & { readonly __brand: '{Agg}Id' }` |
| list<X> | `X[]` | `readonly X[]` |
| Enum | String-Union | String-Union |
| Value Object, Read Model | Schema-Typ | `interface` mit `readonly`-Feldern |
| `required: false` | optionales Feld | `T \| undefined` |

## 2. Struktur-Mapping

```
src/app/
├── app.config.ts / app.routes.ts          # lädt Kontext-Routen lazy
├── shared/                                # UI-Bausteine, Problem-Details-Behandlung, nichts Fachliches
└── {ctx}/
    ├── {ctx}.routes.ts                    # Routen und Provider-Verdrahtung: { provide: {Port}Port, useClass: {Port}HttpAdapter }
    ├── domain/                            # Typen (Read Models, VOs, Enums, Ids), reine Funktionen; KEIN Angular, KEIN RxJS
    ├── application/
    │   ├── {port}.port.ts                 # abstract class {Port}Port, eine Methode je Operation (Promise oder Observable)
    │   └── {port}.facade.ts               # @Injectable, Zustand als Signals, ruft den Port, übersetzt Fehler
    ├── adapter/http/
    │   ├── api.d.ts                       # aus umsetzung/contracts/openapi/{ctx}.yaml generiert, nie von Hand ändern
    │   └── {port}.http-adapter.ts         # extends {Port}Port, HttpClient, DTO ↔ Domäne
    └── ui/
        ├── {seite}-page/                  # eine geroutete Seite je Eintrag unter „Seiten“ in konzeption/ux/{ctx}/ux.md
        └── components/                    # präsentationale Komponenten (input()/output(), keine Services), z. B. {op}-form für Operationen ohne eigene Seite
```

| Modell | Konstrukt |
|---|---|
| Driving Port (Akteur ≠ system) | `{Port}Port` (Port) + `{Port}Facade` (Anwendung) |
| Command | Facade-Methode `{command}()`, typisiertes Formular für die `params`, die laut UX-Spezifikation eingegeben werden, auf der dort genannten Seite |
| Query / Read Model | Facade-Methode `lade{Query}()`, Ergebnis als `Signal<{ReadModel} \| undefined>` |
| `failsWith` | Facade bildet Problem-Details-`type` auf eine Fehlerart ab; Texte aus der UX-Spezifikation in `ui/fehlertexte.ts` |
| Invariante | optional als reine Prüffunktion in `domain` (Benutzerführung), Name nennt die ID |

Lokaler Bestand: Dieses Binding hält keinen. Verlangt die UX-Spezifikation Operationen ohne Verbindung, als Lücke melden. Einen Kontext ohne Backend bietet dieses Binding nicht an, auch das als Lücke melden.

Konventionen: Standalone Components, `inject()`, Signals, `ChangeDetectionStrategy.OnPush`, eingebauter Control Flow (`@if`, `@for`), typisierte Reactive Forms. Fachbegriffe aus dem Modell 1:1 in Namen und Texten verwenden.

## 3. Abhängigkeitsregel und ihre Durchsetzung

Vorlage `templates/eslint.boundaries.mjs` in die ESLint-Flat-Config übernehmen (Pakete: `eslint-plugin-boundaries`, `eslint-import-resolver-typescript`, `angular-eslint`). Regeln:
- `domain` → nur eigene `domain` und `shared`; keine Imports von `@angular/*` oder `rxjs`
- `application` → eigene `domain` und `application`, `shared`
- `adapter` → eigene `domain` und `application`, `shared`
- `ui` → eigene `domain` und `application`, `shared` (**nie** `adapter`)
- kein Kontext importiert aus einem anderen Kontext
Verstöße sind Fehler, der Lint-Lauf gehört zur Architekturprüfung. Die Vorlage folgt der Konfigurationssyntax von eslint-plugin-boundaries 5. Bei einer anderen Plugin-Version die Syntax anpassen, die Regeln aber nicht lockern.

## 4. Schnitt der Oberfläche
Ein Ordner und ein lazy geladener Routenbereich je Bounded Context (`/{ctx}/...`). Kontextübergreifende Navigation nur über Routen, nie über Imports. Innerhalb des Kontexts bestimmt die UX-Spezifikation (Skill `fabric-method:ux-design`) Seiten und Navigation. Eine Seite darf mehrere Facades ihres Kontexts nutzen. Der HTML-Entwurf unter `konzeption/ux/{ctx}/` ist keine Codevorlage, umgesetzt wird mit den Bausteinen aus `options.ui` und `shared/`.

## 5. API-Vertrag
- `npx openapi-typescript ../contracts/openapi/{ctx}.yaml -o src/app/{ctx}/adapter/http/api.d.ts` (Pfad relativ zu `stack.frontend.path` anpassen). Nach jeder Vertragsänderung neu generieren.
- Der HTTP-Adapter nutzt **nur** Pfade aus dem Vertrag und `options.apiBaseUrl` als Präfix.
- `shared/problem-details.ts`: liest `application/problem+json`, liefert `{ type, title, detail }`.
- Entwicklung: `proxy.conf.json` leitet `/api` an `options.backendUrl` weiter.

## 6. Tests

| Ebene | Inhalt |
|---|---|
| domain | reine Funktionen, ohne TestBed |
| application | Facade mit Fake-Port (`{ provide: {Port}Port, useValue: fake }`): Zustände, Fehlerabbildung je `failsWith` |
| adapter | `HttpTestingController`: Pfad, Methode und Body laut Vertrag, DTO-Mapping |
| ui | Komponententest der Seite: Formular, Anzeige des Read Models, Fehlermeldung bei 409, alle Zustände der UX-Spezifikation |
| Architektur | ESLint mit boundaries-Regeln |

Testrunner: der Standard der eingesetzten Angular-CLI-Version.

**Akzeptanztests:** Dieses Binding führt die Feature-Dateien unter `konzeption/stories/` nicht selbst aus. Durch die Oberfläche laufen sie in der Rolle `systemtest`. Dafür müssen Bedienelemente über Rolle und Beschriftung auffindbar sein und Meldungen den Texten der UX-Spezifikation entsprechen.

## 7. Projektgerüst und Befehle

Gerüst unter `stack.frontend.path`: `npx @angular/cli@{options.angular} new <name> --directory . --routing --style=scss --ssr=false --skip-git`, dann `ng add angular-eslint`, boundaries-Vorlage einbinden, `proxy.conf.json` und `shared/` anlegen, `openapi-typescript` als devDependency.

| Befehl | Aufruf (im `path`) |
|---|---|
| build | `npm run build` |
| test | `npm test -- --watch=false` |
| architekturprüfung | `npx eslint src/app` |
| start | `npx ng serve --proxy-config proxy.conf.json` |
| start für Systemtests | `npx ng serve --port {port} --proxy-config proxy.e2e.conf.json` |

`proxy.e2e.conf.json` wie `proxy.conf.json`, das Ziel ist der Systemtest-Port des Backends.

## 8. Optionen (`stack.frontend.options`)

| Schlüssel | Standard | Bedeutung |
|---|---|---|
| `angular` | `latest` | Version der Angular CLI |
| `ui` | `none` | `none` oder `angular-material` |
| `apiBaseUrl` | `/api` | Präfix für alle API-Aufrufe |
| `backendUrl` | `http://localhost:8080` | Ziel des Dev-Proxys |
| `locale` | `de` | Sprache für Pipes und Texte |

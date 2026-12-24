---
name: rest-api-contract
description: Leitet aus model.yaml deterministisch einen OpenAPI-Vertrag (umsetzung/contracts/openapi/<kontext>.yaml) ab, den Backend und Frontend unabhängig von ihrer Technik einhalten. Nutzen, wenn der API-Vertrag erstellt, aktualisiert oder gegen das Modell geprüft wird.
---

# REST-API-Vertrag aus dem Modell

Der API-Vertrag ist der Driving Adapter „HTTP“ in Form einer Spezifikation. Er wird **vor** der Implementierung aus dem Modell erzeugt (API-first). Das Backend-Binding implementiert ihn, das Frontend-Binding konsumiert ihn. So bleiben beide Seiten unabhängig austauschbar.

Ablage: `umsetzung/contracts/openapi/<kontext-kleingeschrieben>.yaml`, OpenAPI 3.1.

## Abbildungsregeln

Notation: `kebab(X)` wandelt PascalCase in kebab-case (`MediumAusleihen` → `medium-ausleihen`), `ctx` = `kebab(context)`, `agg` = `kebab(Aggregatname)`.

| Modell | HTTP |
|---|---|
| Driving Port mit `actor` ≠ `system` | wird exponiert; Ports mit `actor: system` werden **nicht** über HTTP exponiert |
| Command mit `creates: true` | `POST /api/{ctx}/{agg}` → `201 Created`, Header `Location`, Body `{ "id": "<identity>" }` |
| sonstiger Command | `POST /api/{ctx}/{agg}/{id}/{kebab(Command)}` → `200` mit Body `{ "result": ... }`, falls der Command `returns` hat, sonst `204` |
| Query | `GET /api/{ctx}/{kebab(Query)}`; Parameter als Query-Parameter, ein Parameter `<agg>Id` des eigenen Aggregats als Pfad: `GET /api/{ctx}/{agg}/{id}/{kebab(Query)}` |
| Command-/Query-`params` | Request-Body-Schema `<Command>Request` bzw. Query-Parameter |
| Read Model | Schema gleichen Namens |
| Value Object / Enum | Schema gleichen Namens (Enum als `type: string`, `enum: [...]`) |
| Identity | `type: string, format: uuid` (bzw. passend zu `basedOn`) |
| `failsWith`-Fehler | `409 Conflict`, `application/problem+json` (RFC 9457), `type: urn:problem:{ctx}:{kebab(Fehler)}` |
| ungültige Eingabe (Value-Object-Regel verletzt) | `400 Bad Request`, Problem Details, `type: urn:problem:validation` |
| Aggregat nicht gefunden | `404 Not Found`, Problem Details |

`operationId` = Name des Commands bzw. der Query in camelCase. `tags` = Name des Driving Ports.

## Typen

| Modell | OpenAPI |
|---|---|
| string, text | `string` |
| integer | `integer`, `format: int64` |
| decimal | `string`, `format: decimal` (kein Gleitkomma über die Leitung) |
| boolean | `boolean` |
| date / time | `string`, `format: date` / `format: time` |
| datetime | `string`, `format: date-time` (UTC, mit `Z`) |
| duration | `string`, `format: duration` (ISO-8601, z. B. `PT2H15M`) |
| uuid | `string`, `format: uuid` |
| list<X> | `array` mit `items` |
| `required: false` | nicht in `required` |

## Vorgehen
1. Modell validieren (Skill `domain-model`).
2. Vertrag nach obigen Regeln schreiben bzw. aktualisieren; nichts erfinden, was nicht im Modell steht.
3. Prüfen: Jede exponierte Operation hat genau einen Pfad, jedes `failsWith` taucht als 409-Antwort mit eigenem `type` auf.
4. Änderungen am Vertrag sind abwärtskompatibel, sonst neue Version unter `/api/v2/...` und Hinweis in `notes.md`.
